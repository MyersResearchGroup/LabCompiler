/*
 * A page that frames the worksheet keeps it in its own theme by posting
 * { type: "lab-compiler:theme", theme: "light" | "dark" | "system" }.
 * "system" hands the choice back to the reader's preference.
 */
addEventListener("message", event => {
  if (event.source !== parent || event.data?.type !== "lab-compiler:theme") return;
  const { theme } = event.data;
  if (theme === "light" || theme === "dark") document.documentElement.dataset.theme = theme;
  else if (theme === "system") delete document.documentElement.dataset.theme;
});
