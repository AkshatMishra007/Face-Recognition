# Face Recognition Attendance System

A real-time face recognition attendance system with Redis cloud integration for live data updates.

## Features

- Real-time face detection and recognition
- Automatic attendance marking
- Redis cloud integration for live data storage
- Visual feedback with mode indicators (Active, Marked, Already Marked)
- Duplicate attendance prevention
- Timestamped attendance logs

## Prerequisites

- Python 3.12+
- Redis Cloud account (free tier available)
- Webcam

## Installation

1. Clone the repository:

```bash
git clone https://github.com/AkshatMishra007/Face-Recognition
cd face_recognition_project
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Set up Redis Cloud:
   - Create a free account at [Redis Cloud](https://redis.com/try-free/)
   - Create a new database
   - Copy your Redis URL and token

4. Configure environment variables:
   - Copy `.env.example` to `.env`
   - Update `.env` with your Redis credentials:
   ```
   REDIS_URL=rediss://default:YOUR_TOKEN@YOUR_REDIS_HOST:PORT
   REDIS_TOKEN=YOUR_TOKEN
   ```

## Project Structure

```
face_recognition_project/
├── app.py                      # Main attendance application
├── encodeGenerator.py          # Face encoding generator
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables (create this)
├── .env.example               # Environment variables template
├── resources/
│   ├── images/                # Student face images
│   │   ├── 46547.jpg
│   │   ├── 65722.jpg
│   │   ├── 73264.jpg
│   │   └── 75482.jpg
│   ├── modes/                 # UI mode indicator images
│   │   ├── 1.jpg
│   │   ├── 2.jpg
│   │   └── 3.jpg
│   └── background.png         # Background image for UI
└── EncodeFile.p              # Generated face encodings
```

## Usage

### 1. Add Student Images

Place student face images in `resources/images/` directory. The filename (without extension) will be used as the student ID.

Example: `46547.jpg` → Student ID: `46547`

### 2. Generate Face Encodings

```bash
python encodeGenerator.py
```

This will:

- Read all images from `resources/images/`
- Generate face encodings using face_recognition library
- Save encodings to `EncodeFile.p`

### 3. Run Attendance System

```bash
python app.py
```

The application will:

- Open webcam
- Detect faces in real-time
- Match faces against known encodings
- Mark attendance in Redis cloud
- Display visual feedback

## Modes

- **Active**: System is ready, no face detected
- **Marked**: Face recognized and attendance marked successfully
- **Already Marked**: Face recognized but attendance already recorded

## Redis Data Structure

Attendance logs are stored in Redis as a list under the key `attendance_log`:

```json
{
  "id": "46547",
  "date": "2026-05-17",
  "time": "12:30:45",
  "mode": "Marked"
}
```

## Troubleshooting

### Face recognition not working

- Ensure student images are clear and well-lit
- Check that `EncodeFile.p` exists (run `encodeGenerator.py`)
- Verify webcam is working

### Redis connection issues

- Check `.env` file contains correct credentials
- Verify Redis database is active
- Ensure network connectivity

### Image loading issues

- Ensure images are in valid format (JPG, PNG)
- Check file permissions
- Verify images are not corrupted

## Dependencies

- opencv-python==4.11.0.86
- face-recognition==1.3.0
- face_recognition_models==0.3.0
- redis==7.4.0
- python-dotenv==1.2.2
- numpy==1.26.4
- Pillow==10.4.0
- dlib-bin==20.0.1

## Notes

- The system uses dlib-bin for Windows compatibility
- Face recognition accuracy depends on image quality
- Redis free tier supports up to 30 connections and 100 ops/sec
- Attendance data persists in Redis cloud

## Security

- Never commit `.env` file to version control
- Keep Redis credentials secure
- Use Redis SSL connections (rediss://)

## License

This project is for educational purposes.
