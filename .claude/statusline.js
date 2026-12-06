let data = "";
process.stdin.on("data", chunk => { data += chunk; });
process.stdin.on("end", () => {
  const value = JSON.parse(data || "{}").context_window?.used_percentage;
  if (typeof value !== "number") return process.stdout.write("Contexto ainda indisponível");
  const color = value < 60 ? 32 : value < 85 ? 33 : 31;
  process.stdout.write(`\x1b[${color}mContexto ${Math.round(value)}%\x1b[0m`);
});
