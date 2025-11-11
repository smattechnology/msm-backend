from typing import Callable
from fastapi import FastAPI
from app.sockets.connection_manager import sio

def create_start_app_handler(app: FastAPI) -> Callable:
    async def start_app() -> None:
        # Initialize services, database, etc.
        print("Application started")
        # You can add database initialization here
    return start_app

def create_stop_app_handler(app: FastAPI) -> Callable:
    async def stop_app() -> None:
        # Cleanup resources
        print("Application stopped")
        # Close database connections, etc.
    return stop_app