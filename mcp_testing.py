import sqlite3
from mcp.server.fastmcp import FastMCP
import signal
import sys

# Initialize MCP server
mcp = FastMCP("SQLite Explorer")

# Setup graceful shutdown
def signal_handler(sig, frame):
    print('Shutting down MCP server...')
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)

# Database path - you may need to update this path
DB_PATH = "C:/Users/Doing/University of Central Florida/UCF_Photovoltaics_GRP - module_databases/Complete_Dataset.db"

@mcp.resource("schema://main")
def get_schema() -> str:
    """Provide the database schema as a resource"""
    conn = sqlite3.connect(DB_PATH)
    schema = conn.execute("SELECT sql FROM sqlite_master WHERE type='table'").fetchall()
    conn.close()
    return "\n".join(sql[0] for sql in schema if sql[0])

@mcp.tool()
def query_data(sql: str) -> str:
    """Execute SQL queries safely"""
    conn = sqlite3.connect(DB_PATH)
    try:
        result = conn.execute(sql).fetchall()
        conn.close()
        return "\n".join(str(row) for row in result)
    except Exception as e:
        conn.close()
        return f"Error: {str(e)}"

# Start the server if this script is run directly
if __name__ == "__main__":
    print("Starting MCP server on http://localhost:3000")
    print("Press Ctrl+C to stop the server")
    try:
        mcp.run(transport='stdio')
    except KeyboardInterrupt:
        print("Server stopped.")