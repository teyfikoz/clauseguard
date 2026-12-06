"""ClauseGuard MCP Server."""
from mcp.server.fastmcp import FastMCP
from . import ClauseGuard

mcp = FastMCP("clauseguard")
_cg = ClauseGuard()


@mcp.tool()
def analyze_clause(text: str) -> dict:
    """Analyze a contract clause for type and risk level."""
    return _cg.analyze(text)


@mcp.tool()
def analyze_contract(full_text: str, split_by: str = "\n\n") -> list:
    """Split contract into clauses and analyze each one."""
    sep = split_by if split_by else "\n\n"
    clauses = [c.strip() for c in full_text.split(sep) if len(c.strip()) > 20]
    return [_cg.analyze(c) for c in clauses[:50]]


if __name__ == "__main__":
    mcp.run(transport="stdio")
