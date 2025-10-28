# XBuilder Platform

This is the working repository for the XBuilder Platform as part of the joint HPI-MIT program 'Designing for Sustainability' and the 'AI Startup Design for the Antropocene' project, supervised by Prof. Svafa Gronfeldt, Frank Pawlitschek (PhD), Michael Mansfeld and Norhan Bayomi (PhD). The backend of this platform is able to analyze startup websites or pitch decks and retrieve information about startups from these sources. The extraction is done via MLLMs. The frontend offers insightful views on the competetiveness and quality of a startup business model as well as highlighting similar ventures. 

## Setup
Frontend and backend communicate via a FlaskAPI and a fastAPI. To run the platform locally perform a setup as follows.

### Config
Please rename `your_config.ini` into `config.ini` and fill in your passwords and keys. Make sure your config is located at root-level.

### Temp directory
Create an empty directory `temp` on root-level. This directory is necessary for the backend to extract pictures from websites or pitch decks.

### Homepath
Create ```paths.py``` on level ```src/extraction/common``` and set the base path accordingly to your homepath:
```
BASE_PATH = "your absolute path to this repository"
```

### Dependencies
We provide working code in Python 3.11.7. Depending on your local machine, try installing the versioned requirements. In case of failure try installing the versionless requirements.

#### Backend
```
pip install -r requirements_ba.txt
```
OR
```
pip install -r requirements_ba_versionless.txt
```
Additionally, the following dependencies are required:
- MongoDB

  MacOS:
  ```
  brew install mongodb
  ```
  Linux:
  ```
  sudo apt install -y mongodb
  ```
- OCR

  MacOS:
  ```
  brew install tesseract-ocr
  ```
  Linux:
  ```
  sudo apt install tesseract-ocr
  ```

#### Frontend
```
pip install -r requirements_fr.txt
```
OR
```
pip install -r requirements_fr_versionless.txt
```
Ensure that poppler is installed as well:
- MacOS:
  ```
  brew install poppler
  ```
- Linux:
  ```
  sudo apt install poppler
  ```

In order to run the platform, you need to run FlaskAPI, fastAPI and MongoDB.

### Runtime
Run MongoDB:
- MacOS:
  ```
  brew services start mongodb-community@7.0
  ```
- Linux:
  ```
  sudo systemctl start mongodb
  ```

Start the backend by running ```main.py``` from level ```src/extraction```.
```
python main.py
```

Start the frondend by running ```app.py``` from level ```src```.
```
python -m src.app
```

### Formatter
The python files of this repo are formatted with `black`. You can install it with `pip install black` and format the whole python code base by running `black src`.
