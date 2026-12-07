"""Assemble packaged templates and assets into one offline worksheet."""

from __future__ import annotations

import base64
from dataclasses import dataclass
from importlib.resources import files

from jinja2 import Environment, PackageLoader, StrictUndefined

import lab.compiler as compiler
from lab.documents.prepare import build_worksheet
from lab.model import encode
from lab.units import number

STYLESHEETS = (
    "worksheet.css",
    "inspector.css",
    "flow-profile.css",
    "preparation.css",
    "responsive.css",
    "print.css",
)
SCRIPTS = ("theme.js", "flow-profile.js", "transfer-motion.js", "preparation.js", "inspector.js")


@dataclass(frozen=True)
class Font:
    family: str
    file: str
    weight: str
    stretch: str = "100%"


# The brand faces, embedded so the worksheet keeps its type offline. Each is
# the Latin subset; characters outside it fall back to the next faces in the
# font stacks in worksheet.css.
FONTS = (
    Font("Lab Display", "crimson-pro-latin-wght-normal.woff2", "200 900"),
    Font("Lab Sans", "archivo-latin-wdth-normal.woff2", "100 900", "62% 125%"),
    Font("Lab Mono", "ibm-plex-mono-latin-400-normal.woff2", "400"),
    Font("Lab Mono", "ibm-plex-mono-latin-600-normal.woff2", "600"),
)

environment = Environment(
    loader=PackageLoader("lab.documents", "templates"),
    autoescape=True,
    undefined=StrictUndefined,
    trim_blocks=True,
    lstrip_blocks=True,
    keep_trailing_newline=True,
)
environment.filters.update(
    number=number,
    coordinate=lambda value: f"{value:.2f}",
    short_time=lambda value: f"{value:.3g}",
    encode=encode,
)


def font_face(font: Font) -> str:
    data = files("lab.documents").joinpath("assets", "fonts", font.file).read_bytes()
    source = f"data:font/woff2;base64,{base64.b64encode(data).decode('ascii')}"
    return (
        f'@font-face {{ font-family: "{font.family}"; font-style: normal; font-display: block; '
        f"font-weight: {font.weight}; font-stretch: {font.stretch}; "
        f'src: url({source}) format("woff2"); }}'
    )


def render(compilation: compiler.Compilation) -> str:
    assets = files("lab.documents").joinpath("assets")
    stylesheet = "\n".join(
        [
            *map(font_face, FONTS),
            *(assets.joinpath(name).read_text(encoding="utf-8") for name in STYLESHEETS),
        ]
    )
    script = "\n".join(assets.joinpath(name).read_text(encoding="utf-8") for name in SCRIPTS)
    return environment.get_template("worksheet.html").render(
        document=build_worksheet(compilation),
        stylesheet=stylesheet,
        script=script,
    )
