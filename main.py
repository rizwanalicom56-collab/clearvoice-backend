from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import noisereduce as nr
from scipy.io import wavfile
from pydub import AudioSegment
import os
import shutil

app = FastAPI()

# Frontend se connect hone ki permission
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"status": "ClearVoice AI Server Running Successfully!"}

@app.post("/clean-audio")
async def clean_audio(file: UploadFile = File(...)):
    temp_input = f"temp_{file.filename}"
    wav_temp = "temp_converted.wav"
    cleaned_output = "cleaned_output.wav"

    try:
        # File save
        with open(temp_input, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Convert to WAV
        audio = AudioSegment.from_file(temp_input)
        audio.export(wav_temp, format="wav")

        # Read WAV
        rate, data = wavfile.read(wav_temp)

        # Stereo to Mono
        if len(data.shape) > 1:
            data_to_process = data[:, 0]
        else:
            data_to_process = data

        # Noise Reduction
        cleaned_data = nr.reduce_noise(y=data_to_process, sr=rate)

        # Save output
        wavfile.write(cleaned_output, rate, cleaned_data.astype(data.dtype))

        # Cleanup temp
        if os.path.exists(temp_input): os.remove(temp_input)
        if os.path.exists(wav_temp): os.remove(wav_temp)

        return FileResponse(cleaned_output, media_type="audio/wav", filename="cleaned_audio.wav")

    except Exception as e:
        if os.path.exists(temp_input): os.remove(temp_input)
        if os.path.exists(wav_temp): os.remove(wav_temp)
        raise HTTPException(status_code=500, detail=str(e))
