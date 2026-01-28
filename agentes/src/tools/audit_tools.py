
import sqlite3
from pathlib import Path
from typing import Dict, Any
from datetime import datetime

DB_PATH = Path(__file__).parent.parent / "data" / "imoveis.db"

def log_audit_tool(
    agent_name: str,
    user_query: str,
    tool_used: str,
    result_status: str,
    execution_time: int = 0,
    parameters: str = "",
    error_message: str = ""
) -> Dict[str, Any]:
    """
    Logs operation audit trail for debugging and analytics.
    
    Args:
        agent_name: Name of the agent that executed
        user_query: User's query
        tool_used: Tool that was used
        result_status: 'success' or 'error'
        execution_time: Execution time in milliseconds
        parameters: JSON string of parameters used
        error_message: Error message if status is error
        
    Returns:
        Dictionary with success status
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO LogAuditoria 
            (nome_agente, query_usuario, tool_usada, status_result, 
             tempo_execucao, parametros, mensagem_erro)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (agent_name, user_query, tool_used, result_status, 
              execution_time, parameters, error_message))
        
        conn.commit()
        log_id = cursor.lastrowid
        conn.close()
        
        return {
            "status": "success",
            "message": "Audit log registered",
            "log_id": log_id
        }
        
    except Exception as e:
        return {"status": "error", "message": f"Audit logging error: {str(e)}"}


def get_audit_logs_tool(limit: int = 50, agent_name: str = None) -> Dict[str, Any]:
    """
    Retrieves recent audit logs for debugging and analytics.
    
    Args:
        limit: Maximum number of logs to retrieve
        agent_name: Optional filter by agent name
        
    Returns:
        Dictionary with list of audit logs
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        query = '''
            SELECT * FROM LogAuditoria 
            WHERE 1=1
        '''
        params = []
        
        if agent_name:
            query += " AND nome_agente = ?"
            params.append(agent_name)
        
        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        logs = []
        for row in rows:
            logs.append({
                "id": row['id'],
                "timestamp": row['timestamp'],
                "agent_name": row['nome_agente'],
                "user_query": row['query_usuario'],
                "tool_used": row['tool_usada'],
                "status": row['status_result'],
                "execution_time_ms": row['tempo_execucao'],
                "parameters": row['parametros'],
                "error_message": row['mensagem_erro']
            })
        
        return {
            "status": "success",
            "count": len(logs),
            "logs": logs
        }
        
    except Exception as e:
        return {"status": "error", "message": f"Database error: {str(e)}"}
