import json
import os
from .ITraceSink import ITraceSink

class JsonlTraceSink(ITraceSink):
    def __init__(self, path):
        self.path = path
        try:
            # Klasör kontrolü ve oluşturma
            directory = os.path.dirname(path)
            if directory and not os.path.exists(directory):
                os.makedirs(directory)
            
            # Dosyanın varlığını kontrol etme / oluşturma ve yazma modunda açma
            # 'a' modu (append) dosya yoksa oluşturur, varsa sonuna ekler.
            # encoding='utf-8' Türkçe karakterler için önemlidir.
            self.file = open(path, 'a', encoding='utf-8', buffering=1) # buffering=1 satır satır yazma sağlar
            
        except Exception as e:
            raise RuntimeError(f"Could not open trace file: {path}") from e

    def publish(self, event):
        try:
            # TraceEvent nesnesini dict'e çevirip JSON string yapıyoruz
            # event.to_dict() metodunu yukarıda TraceEvent sınıfına eklemiştik.
            json_str = json.dumps(event.to_dict(), ensure_ascii=False)
            
            self.file.write(json_str + '\n')
            self.file.flush() # Diske yazmayı garantile
        except Exception:
            # Trace hatası yüzünden pipeline çökmesin.
            pass

    # Yıkıcı metot: Nesne silinirken dosyayı kapat
    def __del__(self):
        try:
            if hasattr(self, 'file') and not self.file.closed:
                self.file.close()
        except:
            pass