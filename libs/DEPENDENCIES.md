# MsOffice Toolkit - DLL Dependencies Guide

## Tổng quan

Document này mô tả chi tiết các DLL dependencies và cách sử dụng đúng để tránh lỗi.

## Cấu trúc thư mục

```
libs/
├── analysis-services/          # TOM/ADOMD DLLs cho PowerBI
│   ├── Microsoft.AnalysisServices.Core.dll
│   ├── Microsoft.AnalysisServices.Tabular.dll
│   └── ... (18 DLLs)
├── tom_net8/                   # TOM .NET 8 (backup)
└── DEPENDENCIES.md             # File này
```

## Module Dependencies

### 1. Excel Module (68 tools)

**Python Packages:**
```
pywin32>=305
```

**System Dependencies:**
- Microsoft Excel (2016+ recommended)
- Windows COM+ Services (tự động có trên Windows)

**DLLs:** Không cần - dùng COM trực tiếp qua pywin32

**Code Pattern:**
```python
import win32com.client as win32
excel = win32.Dispatch("Excel.Application")
```

**Lỗi thường gặp:**
| Lỗi | Nguyên nhân | Fix |
|-----|-------------|-----|
| `com_error: (-2147221005, 'Invalid class string')` | Excel chưa cài | Cài Microsoft Excel |
| `com_error: (-2147418111, 'Call was rejected by callee')` | Excel đang busy | Thử lại sau |
| `AttributeError: 'NoneType'` | Workbook chưa mở | Kiểm tra workbook exists |

---

### 2. PowerBI Module (20 tools)

**Python Packages:**
```
pythonnet>=3.0.0
clr-loader>=0.2.5
psutil>=5.9.0
```

**DLLs Required:**
```
libs/analysis-services/
├── Microsoft.AnalysisServices.Core.dll              # Core TOM
├── Microsoft.AnalysisServices.Tabular.dll           # Tabular model
├── Microsoft.AnalysisServices.AdomdClient.dll       # ADOMD client
├── Microsoft.AnalysisServices.Runtime.Core.dll      # Runtime
├── Microsoft.AnalysisServices.Runtime.Windows.dll   # Windows-specific
└── ... (13 DLLs phụ thuộc khác)
```

**Code Pattern - ADOMD (Read-only):**
```python
import clr
clr.AddReference("Microsoft.AnalysisServices.AdomdClient")
from Microsoft.AnalysisServices.AdomdClient import AdomdConnection

conn = AdomdConnection("Data Source=localhost:1084;")
conn.Open()
```

**Code Pattern - TOM Direct (Read/Write):**
```python
# QUAN TRỌNG: Load coreclr TRƯỚC KHI import clr
from pythonnet import load
load("coreclr")

import clr
sys.path.insert(0, r"libs\analysis-services")
clr.AddReference("Microsoft.AnalysisServices.Tabular")

from Microsoft.AnalysisServices.Tabular import Server
server = Server()
server.Connect("Data Source=localhost:1084;")
```

**Lỗi thường gặp:**
| Lỗi | Nguyên nhân | Fix |
|-----|-------------|-----|
| `System.BadImageFormatException` | Wrong .NET runtime | Dùng `load("coreclr")` trước import |
| `System.IO.FileNotFoundException` | DLL not found | Thêm path: `sys.path.insert(0, "libs")` |
| `DIME protocol error` | Windows Station context | Dùng TOM Direct thay vì C# EXE |
| `ImportError: No module named pythonnet` | Chưa cài pythonnet | `pip install pythonnet` |

**Syntax quan trọng:**
```python
# ✅ ĐÚNG - Load coreclr trước
from pythonnet import load
load("coreclr")
import clr

# ❌ SAI - Import clr trước
import clr  # Mặc định load .NET Framework
from pythonnet import load  # Quá muộn!
```

---

### 3. Ontology Module (4 tools)

**Python Packages:**
```
# Không cần external packages
# Chỉ dùng Python standard library
```

**DLLs:** Không cần

**Code Pattern:**
```python
from ontology import OntologyEngine
engine = OntologyEngine()
```

**Lỗi thường gặp:**
| Lỗi | Nguyên nhân | Fix |
|-----|-------------|-----|
| `ModuleNotFoundError: No module named 'ontology'` | Path chưa set | `sys.path.insert(0, 'src')` |

---

### 4. Utility Module (3 tools)

**Python Packages:**
```
# Không cần external packages
```

**DLLs:** Không cần

---

### 5. Shared Module

**Python Packages:**
```
# Không cần external packages
# Chỉ dùng Python standard library
```

---

## Tổng hợp Dependencies

### By Module

| Module | Python Packages | DLLs | System Requirements |
|--------|----------------|------|---------------------|
| Excel | pywin32 | None | Excel Desktop |
| PowerBI | pythonnet, clr-loader, psutil | 18 DLLs | PowerBI Desktop |
| Ontology | None | None | None |
| Utility | None | None | None |
| Shared | None | None | None |

### By Technology

| Technology | Packages | DLLs | Usage |
|------------|----------|------|-------|
| COM Automation | pywin32 | None | Excel |
| .NET Interop | pythonnet, clr-loader | 18 DLLs | PowerBI |
| Port Detection | psutil | None | PowerBI |
| Native Python | None | None | Ontology, Utility, Shared |

## DLL Loading Order (PowerBI)

```python
# 1. Set runtime
from pythonnet import load
load("coreclr")

# 2. Import clr
import clr
import sys

# 3. Add DLL paths
sys.path.insert(0, r"libs\analysis-services")

# 4. Load references (theo đúng thứ tự)
clr.AddReference("Microsoft.AnalysisServices.Core")
clr.AddReference("Microsoft.AnalysisServices.Tabular")
clr.AddReference("Microsoft.AnalysisServices.AdomdClient")

# 5. Import namespaces
from Microsoft.AnalysisServices.Tabular import Server, Database, Model
from Microsoft.AnalysisServices.AdomdClient import AdomdConnection
```

## Troubleshooting

### Lỗi: `System.BadImageFormatException`

**Nguyên nhân:** Python đang dùng .NET Framework runtime thay vì .NET Core/.NET 5+

**Fix:**
```python
# Phải gọi TRƯỚC KHI import clr
from pythonnet import load
load("coreclr")
```

### Lỗi: `System.IO.FileNotFoundException`

**Nguyên nhân:** Không tìm thấy DLL

**Fix:**
```python
import sys
sys.path.insert(0, r"E:\MsOffice Toolkit\libs\analysis-services")
```

### Lỗi: `DIME protocol error`

**Nguyên nhân:** Windows Station/Desktop context khác nhau giữa interactive và subprocess

**Fix:**
- Dùng TOM Direct (pythonnet) thay vì C# EXE
- Hoặc dùng PowerShell 7+ với .NET 8

### Lỗi: `AttributeError: 'NoneType'`

**Nguyên nhân:** COM object chưa được khởi tạo

**Fix:**
```python
# Kiểm tra trước khi dùng
if excel is None:
    excel = win32.Dispatch("Excel.Application")
```

## References

- [pythonnet Documentation](https://pythonnet.github.io/pythonnet/)
- [Tabular Object Model](https://docs.microsoft.com/analysis-services/tom/)
- [ADOMD.NET](https://docs.microsoft.com/analysis-services/adomd/)
- [pywin32 Documentation](https://github.com/mhammond/pywin32)
