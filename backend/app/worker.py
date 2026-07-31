import os
from celery import Celery
from backend.app.connectors.apple.parser import unzip_and_parse

# Connect celery to the redis server
celery_app = Celery(
    "worker",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/0"
)

@celery_app.task(bind=True)
def parse_file_in_background(self, file_path):
    print(f"Parsing {file_path}...")

    def update_progress(message):
        self.update_state(state='PROGRESS', meta={'message': message})

    extract_to = os.path.join(os.path.dirname(file_path), "temp_extraction")
    
    unzip_and_parse(file_path, extract_to, progress_callback=update_progress)

    return "Finished Parsing"