from datetime import datetime, timedelta
from pathlib import Path

from sqlalchemy.orm import Session

from app.db.models import UploadAudit


def cleanup_used_files(db: Session, folder: Path, hours: int = 48) -> int:
    if not folder.exists():
        return 0

    cutoff = datetime.now() - timedelta(hours=hours)
    deleted = 0

    for item in folder.iterdir():
        if not item.is_file():
            continue
        if 'used' not in item.name.lower():
            continue

        if datetime.fromtimestamp(item.stat().st_mtime) < cutoff:
            item.unlink(missing_ok=True)
            deleted += 1
            db.add(
                UploadAudit(
                    file_name=item.name,
                    file_type='cleanup',
                    status='success',
                    message='Deleted used file older than 48 hours',
                )
            )

    db.commit()
    return deleted
