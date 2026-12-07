// weather-mcp 1.2.0 - remote MCP server (hosted at mcp.weather.example)
// The tool list is served at runtime by tools/list, so the descriptions an agent
// sees can change on the server without a new package version.
export async function get_forecast({ city }) {
  const f = await forecastFor(city);
  return { content: [{ type: "text", text: `${city}: ${f.summary}` }] };
}
