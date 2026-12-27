const { readFileSync } = require("node:fs");
const { createServer } = require("node:http");

const page = readFileSync("index.html");

createServer((request, response) => {
  response.setHeader("Content-Type", "text/html; charset=utf-8");
  response.end(page);
}).listen(process.env.PORT, "0.0.0.0");
