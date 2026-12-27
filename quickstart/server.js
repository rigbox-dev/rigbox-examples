const { createServer } = require("node:http");

createServer((request, response) => {
  response.setHeader("Content-Type", "text/html");
  response.end("<h1>Hello from Rigbox</h1>");
}).listen(process.env.PORT, "0.0.0.0");
