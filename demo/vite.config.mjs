import { readFileSync } from "node:fs";
import { defineConfig } from "vite";

export default defineConfig({
  base: "./",
  server: { fs: { allow: [".."] } },
  plugins: [{
    name: "cafe-demo-downloads",
    apply: "build",
    generateBundle() {
      this.emitFile({
        type: "asset", fileName: "local-jev-cafe.mp4",
        source: readFileSync(new URL("./local-jev-cafe.mp4", import.meta.url)),
      });
      for (const name of ["Amiri-OFL.txt", "Cormorant-OFL.txt", "Noto-OFL.txt"]) {
        this.emitFile({
          type: "asset", fileName: `licenses/${name}`,
          source: readFileSync(new URL(`../static/fonts/${name}`, import.meta.url)),
        });
      }
    },
  }],
});
