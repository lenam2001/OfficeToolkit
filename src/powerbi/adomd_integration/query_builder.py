"""
Query Builder
=============
Build DAX queries and TMSL commands.
"""

import json
from typing import Dict, Any, List, Optional, Union


class QueryBuilder:
    """Build DAX queries."""
    
    @staticmethod
    def select_all(table_name: str, columns: Optional[List[str]] = None, 
                   top: Optional[int] = None) -> str:
        """Build SELECT query."""
        if columns:
            cols = ", ".join(f"[{c}]" for c in columns)
        else:
            cols = "*"
        
        query = f"EVALUATE SELECTCOLUMNS('{table_name}', {cols})"
        
        if top:
            query = f"EVALUATE TOPN({top}, SELECTCOLUMNS('{table_name}', {cols}))"
        
        return query
    
    @staticmethod
    def select_where(table_name: str, column: str, value: Any) -> str:
        """Build SELECT with WHERE clause."""
        return f"EVALUATE FILTER('{table_name}', [{column}] = {repr(value)})"
    
    @staticmethod
    def aggregate(table_name: str, column: str, function: str = "SUM") -> str:
        """Build aggregation query."""
        return f"EVALUATE {{ {function}('{table_name}'[{column}]) }}"
    
    @staticmethod
    def count_rows(table_name: str) -> str:
        """Build COUNTROWS query."""
        return f"EVALUATE {{ COUNTROWS('{table_name}') }}"


class TMSLBuilder:
    """Build TMSL (Tabular Model Scripting Language) commands."""
    
    @staticmethod
    def create_measure(table_name: str, measure_name: str, 
                      dax_expression: str, format_string: str = "#,##0",
                      description: str = "", database: Optional[str] = None) -> str:
        """Build createOrReplace measure command."""
        cmd = {
            "createOrReplace": {
                "object": {
                    "database": database or "",
                    "table": table_name,
                    "measure": measure_name
                },
                "measure": {
                    "name": measure_name,
                    "expression": dax_expression,
                    "formatString": format_string,
                    "description": description
                }
            }
        }
        return json.dumps(cmd)
    
    @staticmethod
    def delete_measure(table_name: str, measure_name: str, 
                      database: Optional[str] = None) -> str:
        """Build delete measure command."""
        cmd = {
            "delete": {
                "object": {
                    "database": database or "",
                    "table": table_name,
                    "measure": measure_name
                }
            }
        }
        return json.dumps(cmd)
    
    @staticmethod
    def create_calculated_column(table_name: str, column_name: str,
                                  dax_expression: str, 
                                  database: Optional[str] = None) -> str:
        """Build create calculated column command."""
        cmd = {
            "createOrReplace": {
                "object": {
                    "database": database or "",
                    "table": table_name,
                    "column": column_name
                },
                "column": {
                    "type": "calculated",
                    "name": column_name,
                    "expression": dax_expression
                }
            }
        }
        return json.dumps(cmd)
    
    @staticmethod
    def refresh_table(table_name: str, database: Optional[str] = None) -> str:
        """Build refresh table command."""
        cmd = {
            "refresh": {
                "type": "full",
                "objects": [
                    {
                        "database": database or "",
                        "table": table_name
                    }
                ]
            }
        }
        return json.dumps(cmd)
    
    @staticmethod
    def create_hierarchy(table_name: str, hierarchy_name: str,
                        levels: List[str], database: Optional[str] = None) -> str:
        """Build create hierarchy command."""
        cmd = {
            "createOrReplace": {
                "object": {
                    "database": database or "",
                    "table": table_name,
                    "hierarchy": hierarchy_name
                },
                "hierarchy": {
                    "name": hierarchy_name,
                    "levels": [{"name": level, "column": level} for level in levels]
                }
            }
        }
        return json.dumps(cmd)
    
    @staticmethod
    def delete_column(table_name: str, column_name: str, database: Optional[str] = None) -> str:
        """Build delete column command."""
        cmd = {
            "delete": {
                "object": {
                    "database": database or "",
                    "table": table_name,
                    "column": column_name
                }
            }
        }
        return json.dumps(cmd)
    
    @staticmethod
    def create_relationship(name: str, from_table: str, from_column: str,
                           to_table: str, to_column: str, database: Optional[str] = None) -> str:
        """Build create relationship command."""
        cmd = {
            "createOrReplace": {
                "object": {
                    "database": database or "",
                    "relationship": name
                },
                "relationship": {
                    "name": name,
                    "fromTable": from_table,
                    "fromColumn": from_column,
                    "toTable": to_table,
                    "toColumn": to_column,
                    "crossFilteringBehavior": "bothDirections",
                    "isActive": True
                }
            }
        }
        return json.dumps(cmd)
    
    @staticmethod
    def delete_relationship(name: str, database: Optional[str] = None) -> str:
        """Build delete relationship command."""
        cmd = {
            "delete": {
                "object": {
                    "database": database or "",
                    "relationship": name
                }
            }
        }
        return json.dumps(cmd)
    
    @staticmethod
    def rename_object(object_type: str, old_name: str, new_name: str,
                     table_name: Optional[str] = None, database: Optional[str] = None) -> str:
        """Build rename object command.
        
        Args:
            object_type: 'table', 'column', 'measure', 'hierarchy'
            old_name: Current name of the object
            new_name: New name for the object
            table_name: Required for column, measure, hierarchy objects
            database: Database name
        """
        obj = {"database": database or ""}
        if table_name and object_type in ["column", "measure", "hierarchy"]:
            obj["table"] = table_name
        obj[object_type] = old_name
        
        cmd = {
            "rename": {
                "object": obj,
                "newName": new_name
            }
        }
        return json.dumps(cmd)
    
    @staticmethod
    def hide_object(object_type: str, object_name: str,
                   table_name: Optional[str] = None, database: Optional[str] = None,
                   hidden: bool = True) -> str:
        """Build hide object command.
        
        Args:
            object_type: 'table' or 'column'
            object_name: Name of the object to hide/unhide
            table_name: Required for column objects
            database: Database name
            hidden: True to hide, False to unhide
        """
        obj = {"database": database or ""}
        if table_name and object_type == "column":
            obj["table"] = table_name
        obj[object_type] = object_name
        
        alter_property = "isHidden"
        if object_type == "table":
            alter_property = "table"
        
        cmd = {
            "alter": {
                "object": obj
            }
        }
        
        if object_type == "table":
            cmd["alter"]["table"] = {"isHidden": hidden}  # type: ignore
        else:
            cmd["alter"][object_type] = {alter_property: hidden}  # type: ignore
            
        return json.dumps(cmd)
    
    @staticmethod
    def refresh_partition(table_name: str, partition_name: str,
                         database: Optional[str] = None) -> str:
        """Build refresh partition command."""
        cmd = {
            "refresh": {
                "type": "full",
                "objects": [
                    {
                        "database": database or "",
                        "table": table_name,
                        "partition": partition_name
                    }
                ]
            }
        }
        return json.dumps(cmd)
    
    @staticmethod
    def refresh_database(database: Optional[str] = None) -> str:
        """Build refresh database command."""
        cmd = {
            "refresh": {
                "type": "full",
                "objects": [
                    {
                        "database": database or ""
                    }
                ]
            }
        }
        return json.dumps(cmd)
