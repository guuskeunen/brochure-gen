// scripts/download-icons.js
const tools = require("@iconify/tools");
const downloadIcons = tools.downloadIcons || tools.default?.downloadIcons;

downloadIcons({
  icons: ["mdi:bed", "mdi:ruler", "mdi:eye", "mdi:calendar"],
  target: "src/assets/icons",
  cleanup: true,
})
  .then(() => {
    console.log("✅ Icons downloaded");
  })
  .catch(console.error);
