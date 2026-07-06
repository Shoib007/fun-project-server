import asyncio
import websockets

# Server port
PORT = 8765


class AudioSession:
    def __init__(self):
        self.packet_count = 0
        self.total_bytes = 0

    def on_packet(self, data: bytes):
        self.packet_count += 1
        self.total_bytes += len(data)
    
    @property
    def total_kb(self):

        return self.total_bytes / 1024.0


# Called whenever a new client connects
async def handle_client(websocket):

    # Print client information
    print(f"Client Connected : {websocket.remote_address}")
    audio_session = AudioSession()

    try:

        # Process messages until the client disconnects
        async for message in websocket:

            # Binary message
            if isinstance(message, bytes):

                # hex_data = " ".join(f"{byte:02X}" for byte in message[:16])
                # print(f"Binary Received : {len(message)} bytes")
                # print(f"First Bytes : {hex_data}")
                audio_session.on_packet(message)
                
                print(f"Packet {audio_session.packet_count} : {len(message)} bytes")
                
                # Echo the same binary data back
                await websocket.send(message)

            # Text message
            else:

                print(f"Text Received : {message}")

                # Echo the text back
                await websocket.send(f"Echo : {message}")

    except websockets.ConnectionClosed:

        print("Client Disconnected")


# Main entry point
async def main():

    # Start WebSocket server
    async with websockets.serve(handle_client, "0.0.0.0", PORT):

        print(f"WebSocket Server Running on ws://0.0.0.0:{PORT}")

        # Run forever
        await asyncio.Future()


# Start asyncio event loop
if __name__ == "__main__":

    asyncio.run(main())