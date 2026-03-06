"""
Query Manager
=============
Manage Power Query operations.
"""

from typing import Dict, Any, List


class QueryManager:
    """Manage Power Query operations."""
    
    def __init__(self, workbook):
        """
        Initialize with workbook object.
        
        Args:
            workbook: Excel Workbook COM object
        """
        self._wb = workbook
    
    def create_query(self, query_name: str, m_code: str) -> Dict[str, Any]:
        """Create or update a Power Query."""
        try:
            queries = self._wb.Queries
            
            # Check if query exists
            found = False
            for q in queries:
                if q.Name == query_name:
                    q.Formula = m_code  # Update existing
                    found = True
                    break
            
            if not found:
                # Create new query
                queries.Add(Name=query_name, Formula=m_code)
            
            return {
                "success": True,
                "message": f"Created/Updated Power Query '{query_name}'",
                "query_name": query_name
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def delete_query(self, query_name: str) -> Dict[str, Any]:
        """Delete a Power Query."""
        try:
            queries = self._wb.Queries
            
            for q in queries:
                if q.Name == query_name:
                    q.Delete()
                    return {
                        "success": True,
                        "message": f"Deleted query '{query_name}'"
                    }
            
            return {"success": False, "error": f"Query '{query_name}' not found"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def refresh_query(self, query_name: str) -> Dict[str, Any]:
        """Refresh a specific Power Query."""
        try:
            queries = self._wb.Queries
            
            found = False
            for q in queries:
                if q.Name == query_name:
                    # Refresh the query
                    for conn in self._wb.Connections:
                        if query_name in conn.Name:
                            conn.Refresh()
                            found = True
                            break
                    break
            
            if not found:
                return {"success": False, "error": f"Query '{query_name}' not found"}
            
            return {
                "success": True,
                "message": f"Refreshed query '{query_name}'"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def list_queries(self) -> Dict[str, Any]:
        """List all Power Queries."""
        try:
            queries = []
            for q in self._wb.Queries:
                queries.append({
                    "name": q.Name,
                    "formula": q.Formula[:100] + "..." if len(q.Formula) > 100 else q.Formula
                })
            
            return {
                "success": True,
                "queries": queries,
                "count": len(queries)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def remove_duplicates(self, query_name: str, column_name: str) -> Dict[str, Any]:
        """Remove duplicate rows based on column."""
        m_code = f'''
let
    Source = Excel.CurrentWorkbook(){{[Name="{query_name}"]}}[Content],
    RemovedDuplicates = Table.Distinct(Source, {{"{column_name}"}})
in
    RemovedDuplicates
'''
        return self.create_query(f"{query_name}_NoDuplicates", m_code)
    
    def clean_text(self, query_name: str, column_name: str) -> Dict[str, Any]:
        """Clean and trim text."""
        m_code = f'''
let
    Source = Excel.CurrentWorkbook(){{[Name="{query_name}"]}}[Content],
    Cleaned = Table.TransformColumns(Source, {{{{"{column_name}", Text.Trim}}}})
in
    Cleaned
'''
        return self.create_query(f"{query_name}_Cleaned", m_code)
    
    def handle_errors(self, query_name: str, replacement_value: str = "null") -> Dict[str, Any]:
        """Replace errors."""
        m_code = f'''
let
    Source = Excel.CurrentWorkbook(){{[Name="{query_name}"]}}[Content],
    ReplacedErrors = Table.ReplaceErrorValues(Source, {{{{each _, "{replacement_value}"}}}})
in
    ReplacedErrors
'''
        return self.create_query(f"{query_name}_ErrorsHandled", m_code)
    
    def split_column(self, query_name: str, column_name: str, delimiter: str = ",") -> Dict[str, Any]:
        """Split column by delimiter."""
        m_code = f'''
let
    Source = Excel.CurrentWorkbook(){{[Name="{query_name}"]}}[Content],
    SplitColumn = Table.SplitColumn(Source, "{column_name}", Splitter.SplitTextByDelimiter("{delimiter}", QuoteStyle.Csv))
in
    SplitColumn
'''
        return self.create_query(f"{query_name}_Split", m_code)
    
    def pivot(self, query_name: str, pivot_column: str, values_column: str) -> Dict[str, Any]:
        """Pivot table."""
        m_code = f'''
let
    Source = Excel.CurrentWorkbook(){{[Name="{query_name}"]}}[Content],
    Pivoted = Table.Pivot(Source, List.Distinct(Source[{pivot_column}]), "{pivot_column}", "{values_column}", List.Sum)
in
    Pivoted
'''
        return self.create_query(f"{query_name}_Pivot", m_code)
    
    def unpivot(self, query_name: str, keep_columns: list) -> Dict[str, Any]:
        """Unpivot table."""
        columns_str = "{" + ", ".join(f'"{col}"' for col in keep_columns) + "}"
        m_code = f'''
let
    Source = Excel.CurrentWorkbook(){{[Name="{query_name}"]}}[Content],
    Unpivoted = Table.UnpivotOtherColumns(Source, {columns_str}, "Attribute", "Value")
in
    Unpivoted
'''
        return self.create_query(f"{query_name}_Unpivot", m_code)
    
    def merge_queries(self, left_query: str, right_query: str, left_column: str, 
                     right_column: str, join_type: str = "inner") -> Dict[str, Any]:
        """Merge two Power Queries."""
        join_kind_map = {
            "inner": "JoinKind.Inner",
            "left": "JoinKind.LeftOuter",
            "right": "JoinKind.RightOuter",
            "full": "JoinKind.FullOuter"
        }
        join_kind = join_kind_map.get(join_type, "JoinKind.Inner")
        
        m_code = f'''
let
    LeftTable = Excel.CurrentWorkbook(){{[Name="{left_query}"]}}[Content],
    RightTable = Excel.CurrentWorkbook(){{[Name="{right_query}"]}}[Content],
    Merged = Table.NestedJoin(LeftTable, {{"{left_column}"}}, RightTable, {{"{right_column}"}}, "RightTable", {join_kind}),
    Expanded = Table.ExpandTableColumn(Merged, "RightTable", Table.ColumnNames(RightTable))
in
    Expanded
'''
        return self.create_query(f"{left_query}_{right_query}_Merged", m_code)
    
    def append_queries(self, query_names: list) -> Dict[str, Any]:
        """Append multiple Power Queries."""
        tables_str = "{" + ", ".join(f'Excel.CurrentWorkbook(){{[Name="{q}"]}}[Content]' for q in query_names) + "}"
        m_code = f'''
let
    Tables = {tables_str},
    Appended = Table.Combine(Tables)
in
    Appended
'''
        return self.create_query("Appended_Query", m_code)
