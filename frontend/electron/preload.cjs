const { contextBridge } = require("electron");

contextBridge.exposeInMainWorld("parkingAPI", {
  version: "0.1.0",
});
