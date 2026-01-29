from pynetdicom import AE, evt, AllStoragePresentationContexts
from pynetdicom.sop_class import Verification
import threading
from network.server.module.handler import handle_store, handle_echo
from network.server.module.valid_check import check_valid_dcm
from collections import defaultdict
from pathlib import Path
import time
from functools import partial

class Server:
    def __init__(self, data_dir : str, server_aet : str, receive_port : int, check_time : int):
        self.data_dir = Path(data_dir)
        self.port = receive_port
        self.check_time = check_time
        self.dict_uid_lasttime = defaultdict(float)
        self.life = False

        self.server = AE()
        self.server.ae_title = server_aet
        self.checker = None
        # Add all STORAGE presentation contexts
        for context in AllStoragePresentationContexts:
            self.server.add_supported_context(context.abstract_syntax)

        # Add Verification (C-ECHO)
        self.server.add_supported_context(Verification)

        self.handlers = [
            (evt.EVT_C_STORE, partial(handle_store, data_dir=self.data_dir, dict_uid_lasttime=self.dict_uid_lasttime)),  # 이미지 저장 요청 처리
            (evt.EVT_C_ECHO, handle_echo)     # 연결 확인 요청 처리
        ]

    def check_complete_loop(self):
        while self.life:
            now = time.time()
            for study_uid in list(self.dict_uid_lasttime.keys()):
                if now - self.dict_uid_lasttime[study_uid] >= self.check_time:  # 5초 동안 아무것도 안 왔으면
                    print(f"[!] Study {study_uid} complete")
                    
                    Dicom_DIR = self.data_dir / (study_uid)
                    if check_valid_dcm(Dicom_DIR):
                        print(f"{study_uid} dicom files is valid")
                    del self.dict_uid_lasttime[study_uid]
            time.sleep(self.check_time)
    
    def start_server(self):
        if self.life:
            return
        self.life = True
        self.checker = threading.Thread(target=self.check_complete_loop, daemon=True)
        self.checker.start()

        print(f"[*] DICOM C-STORE SCP waiting on port {self.port}...")
        self.server.start_server(("0.0.0.0", self.port), evt_handlers=self.handlers, block=False)
                
    def end_server(self):
        if not self.life:
            return
        self.life = False
        self.server.shutdown()
        print(f"[*] Terminated Server...")
