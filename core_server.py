import asyncio
import json
import random
import math
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.websocket("/ws/data")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    print("[啟動] 數值推演矩陣連線成功")
    tick = 0
    try:
        while True:
            tick += 1
            # 這裡替換為未來真實的數學推演模型
            payload = {
                "tick": tick,
                "lambda_val": round(random.uniform(0.01, 0.08), 4), # 蓋格衰變常數
                "gamma_val": round(random.uniform(0.8, 1.5), 4),    # 綜合商數
                "waves": [round(abs(math.sin(tick*0.1 + i)), 4) for i in range(3)], # 曲線圖資料
                "raw_matrix": [round(random.random(), 4) for _ in range(6)], # 原始狀態向量
                "log": f"Tick {tick}: 系統狀態更新" if tick % 10 == 0 else "" # 簡易日誌
            }
            await websocket.send_text(json.dumps(payload))
            await asyncio.sleep(0.1) # 10Hz 輸出
    except Exception as e:
        print(f"[斷線] 終止推演: {e}")

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="error")
