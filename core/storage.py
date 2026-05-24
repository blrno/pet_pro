from django.core.files.storage import FileSystemStorage
import os

class NoLockFileSystemStorage(FileSystemStorage):
    """Storage que não usa fcntl.flock, compatível com Termux/Android."""
    def _save(self, name, content):
        full_path = self.path(name)
        directory = os.path.dirname(full_path)
        if not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)
        # Escreve o arquivo sem lock
        with open(full_path, 'wb') as f:
            for chunk in content.chunks():
                f.write(chunk)
        return name