import firebase_admin
from firebase_admin import credentials
import pyrebase

# Load Firebase Admin SDK
cred = credentials.Certificate("/Users/imrankhattak/Desktop/vogsnapApi/config/vogsnapapi-firebase-adminsdk-fbsvc-2feb97ab57.json")  # Downloaded from Firebase Console
firebase_admin.initialize_app(cred)

# Firebase Config for Client-Side Auth
firebase_config = {
    "apiKey": "AIzaSyCMV6AoJAGbrrkCtxDqCG_2RwPzSlcWuAM",
    "authDomain": "vogsnapapi.firebaseapp.com",
    "databaseURL": "",
    "projectId": "vogsnapapi",
    "storageBucket": "vogsnapapi.firebasestorage.app",
    "messagingSenderId": "522920036811",
    "appId": "1:522920036811:web:02e7a35a6a9ab4a4fb4e4e"
}

firebase = pyrebase.initialize_app(firebase_config)
auth_client = firebase.auth()
