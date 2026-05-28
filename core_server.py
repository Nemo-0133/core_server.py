import asyncio
import json
import math
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from math_engine import QuantumStateEngine  # 這裡把大腦接進來了

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.websocket("/ws/data")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    print("[系統] 數值推演矩陣連線成功，啟動 SDE 引擎")
    
    engine = QuantumStateEngine(num_branches=3)
    tick = 0
    
    try:
        while True:
            tick += 1
            base_lambda = 0.05
            gamma_val = 1.0 + math.sin(tick * 0.05) * 0.5 
            
            # 將參數送入大腦進行運算
            new_state, actual_lambda, collapsed, msg = engine.step(base_lambda, gamma_val)
            
            log_text = msg if collapsed else (f"Tick {tick}: 系統狀態演化中..." if tick % 20 == 0 else "")

            payload = {
                "tick": tick,
                "lambda_val": actual_lambda,
                "gamma_val": gamma_val,
                "waves": new_state,
                "raw_matrix": new_state + [0, 0, 0],
                "log": log_text
            }
            await websocket.send_text(json.dumps(payload))
            
            if collapsed:
                await asyncio.sleep(1.5)  # 坍縮後暫停一下讓你看清楚
                engine = QuantumStateEngine(num_branches=3) # 重置波函數
            else:
                await asyncio.sleep(0.1)
                
    except Exception as e:
        print(f"[斷線] 終止推演: {e}")

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="error")
