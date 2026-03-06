# MCP Server for Power BI & Excel Automation

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![MCP](https://img.shields.io/badge/MCP-1.0+-green.svg)](https://modelcontextprotocol.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

AI-powered automation server for Power BI Desktop and Microsoft Excel via Model Context Protocol (MCP).

## 🎯 Features

### Power BI Desktop Integration
- **DAX Measures**: Create, update, delete measures with formatting
- **Model Exploration**: List tables, columns, and relationships
- **Query Execution**: Run DAX queries and retrieve results
- **TMSL Commands**: Execute Tabular Model Scripting Language commands
- **Automatic Port Detection**: Finds Power BI Desktop automatically

### Microsoft Excel Integration
- **Power Query**: Create and update M code queries
- **Cell Operations**: Get/set values and formulas
- **Range Operations**: Work with 2D arrays efficiently
- **VBA Support**: Execute macros programmatically
- **Worksheet Management**: Create, delete, list sheets

## 📋 Requirements

- **OS**: Windows 10/11 (required for COM automation)
- **Power BI Desktop**: Latest version
- **Microsoft Excel**: Office 365 / 2016+

## 🚀 Quick Start (One Click!)

### Simple Installation
Just double-click `setup.bat` in the project folder:

```
setup.bat
```

That's it! The script will:
1. Download Micromamba (~8MB) to `C:\Users\<You>\AppData\Local\Micromamba\`
2. Create Python 3.13 environment with all dependencies
3. Create `run_server.bat` for easy launching
4. Ask if you want to start the server immediately

### Run the Server
After setup, just double-click:
```
run_server.bat
```

Or configure your AI client with:
```json
{
  "mcpServers": {
    "msoffice": {
      "command": "C:\\Users\\<You>\\AppData\\Local\\Micromamba\\micromamba.exe",
      "args": ["-r", "C:\\Users\\<You>\\AppData\\Local\\Micromamba\\root", "run", "-n", "msoffice_toolkit", "python", "C:\\path\\to\\mcp_server.py"]
    }
  }
}
```

*(Check `environment_info.txt` for exact paths after installation)*

## 📁 Project Structure

### Domain-based Architecture (Migration Complete)
The project has been refactored from monolithic to domain-based architecture for better maintainability:

```
src/
├── excel/              # 68 Excel automation tools
│   ├── handlers/       # Excel handler functions (organized by priority)
│   └── tools/          # Excel tool definitions (organized by priority)
├── powerbi/            # 8 Power BI automation tools
│   ├── handlers/       # Power BI handler functions (ADOMD/TMSL)
│   └── tools/          # Power BI tool definitions
├── utility/            # 3 Utility tools (file system operations)
│   ├── handlers/       # Utility handler functions
│   └── tools/          # Utility tool definitions
├── shared/             # Shared infrastructure
│   ├── config/         # Configuration management
│   ├── errors/         # Error handling and formatting
│   ├── logging/        # Structured logging
│   ├── validation/     # Input validation
│   └── utils/          # Common utilities
└── mcp_server/         # MCP server core

tools/                  # Legacy module (backward compatibility)
├── excel/              # Legacy Excel tool definitions
├── powerbi/            # Legacy Power BI tool definitions
├── utility/            # Legacy Utility tool definitions
└── __init__.py         # Re-exports from domain structure

handlers/               # Legacy handlers (backward compatibility)
├── excel_handler.py    # Excel COM automation
├── powerbi_handler.py  # Power BI ADOMD/.NET integration
└── __init__.py         # Re-exports from domain structure

config/                 # Configuration files
tests/                  # Unit tests
docs/                   # Documentation
deployment/             # Installation scripts
libs/                   # .NET DLLs for Power BI
logs/                   # Application logs

main.py                 # MCP server entry point (uses domain structure)
mcp_server.py           # Legacy entry point (backward compatibility)
```

**Key Changes:**
- **Phase 1**: Foundation setup with shared infrastructure
- **Phase 2**: Excel domain migration (68 tools)
- **Phase 3**: Power BI domain migration (8 tools)  
- **Phase 4**: Utility domain migration (3 tools) + completion

## 🔧 Configuration

Edit `config/settings.yaml`:
```yaml
powerbi:
  auto_detect_port: true
  connection_timeout: 30

excel:
  visible: true
  display_alerts: false

logging:
  level: INFO
  file: logs/mcp_server.log
```

## 🔍 Troubleshooting

### Setup Issues
- **"Download failed"**: Check internet connection
- **"Permission denied"**: Try running as Administrator, or move project to user folder

### Power BI Connection Issues
- Ensure Power BI Desktop is running
- Check port detection: `python debug/check_tom.py`
- Verify DLLs in `libs/` directory

### Excel Issues
- Ensure Excel is installed
- Check COM permissions
- Run `python debug/check_status.py`

### Pythonnet Issues
- Ensure .NET 6.0+ is installed
- Check `DOTNET_ROOT` environment variable

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Model Context Protocol](https://modelcontextprotocol.io)
- [pythonnet](https://pythonnet.github.io) for .NET integration
- [pywin32](https://github.com/mhammond/pywin32) for COM automation
