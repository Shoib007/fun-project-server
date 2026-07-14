import asyncio
import queue

import sounddevice as sd
import websockets

# ------------------------------------------------------------------
# Configuration
# ------------------------------------------------------------------

PORT = 8765

SAMPLE_RATE = 16000

CHANNELS = 1

BLOCK_SIZE = 512

# ------------------------------------------------------------------
# Audio Queue
# ------------------------------------------------------------------

audio_queue = queue.Queue(maxsize=100)

# ------------------------------------------------------------------
# Audio Output Callback
# ------------------------------------------------------------------


def audio_callback(outdata, frames, time, status):

    if status:
        print(status)

    try:

        # Get one PCM frame
        data = audio_queue.get_nowait()

        # Copy into output buffer
        outdata[:] = data

    except queue.Empty:

        # Play silence
        outdata.fill(0)


# ------------------------------------------------------------------
# WebSocket Client
# ------------------------------------------------------------------


async def handle_client(websocket):

    print(f"Client Connected : {websocket.remote_address}")

    try:

        async for message in websocket:

            if isinstance(message, bytes):

                import numpy as np

                # Convert raw bytes to int16 PCM
                # pcm = np.frombuffer(message, dtype=np.int16)
                GAIN = 3.0
                pcm = np.frombuffer(message, dtype=np.int16)
                pcm = np.clip(pcm.astype(np.int32) * GAIN, -32768, 32767).astype(np.int16)

                try:

                    audio_queue.put_nowait(pcm.reshape(-1, 1))

                except queue.Full:
                    pass

            else:

                print(message)

    except websockets.ConnectionClosed:

        print("Client Disconnected")


# ------------------------------------------------------------------
# Main
# ------------------------------------------------------------------


async def main():

    stream = sd.OutputStream(
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        dtype='int16',
        blocksize=BLOCK_SIZE,
        callback=audio_callback
    )

    stream.start()

    async with websockets.serve(handle_client, "0.0.0.0", PORT):

        print(f"Listening on ws://0.0.0.0:{PORT}")

        await asyncio.Future()


if __name__ == "__main__":

    asyncio.run(main())