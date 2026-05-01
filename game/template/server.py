from fastapi import FastAPI, WebSocket
import uvicorn
import json

app = FastAPI()

# Database: Tracks Geo and best Distance for "player_1"
save_db = {"player_1": {"geo": 0, "best_dist": 0}}

@app.websocket("/ws/hollow_knight/{player_id}")
async def game_loop(websocket: WebSocket, player_id: str):
    await websocket.accept()
    print(f"Cloud Save Connected: {player_id}")
    
    # 1. On connect, send the saved stats back to the game
    if player_id in save_db:
        await websocket.send_text(json.dumps(save_db[player_id]))

    try:
        while True:
            # 2. Receive new stats (Geo and Distance)
            data = await websocket.receive_text()
            msg = json.loads(data)
            
            if msg["type"] == "update":
                save_db[player_id]["geo"] = msg["geo"]
                if msg["dist"] > save_db[player_id]["best_dist"]:
                    save_db[player_id]["best_dist"] = msg["dist"]
                
                print(f"Synced Cloud Save -> Geo: {save_db[player_id]['geo']}, Best Dist: {save_db[player_id]['best_dist']}")
    except:
        print(f"Cloud Save Disconnected: {player_id}")

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)