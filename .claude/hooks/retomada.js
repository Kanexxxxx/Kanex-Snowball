const fs = require("node:fs");
const path = require("node:path");
const file = path.join(process.cwd(), "PASSAGEM.md");
if (fs.existsSync(file) && fs.statSync(file).size <= 16384) {
  process.stdout.write(fs.readFileSync(file, "utf8").split(/\r?\n/).slice(0, 40).join("\n"));
}
