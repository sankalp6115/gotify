import os
from dotenv import load_dotenv
from gotify import Gotify


def main() -> None:
    load_dotenv()

    gotify = Gotify(
        server=os.getenv("GOTIFY_SERVER"),
        token=os.getenv("GOTIFY_TOKEN"),
    )

    gotify.success("Backup", "Completed")
    gotify.info("Sync", "Started")
    gotify.warning("Storage", "90% full")
    gotify.error("OCR", "Model crashed")
    gotify.send("Server", "Custom message", priority=1)


if __name__ == "__main__":
    main()

