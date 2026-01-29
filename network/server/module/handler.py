import time

"""
해당 코드는 실제 PACS에서 dicom 파일을 전송하는 protocol에 따라
각 event를 처리하는 handler를 구성한 코드입니다.
"""

def handle_echo(event):
    """Handle a C-ECHO request."""
    # 0x0000은 DICOM 표준에서 'Success'를 의미합니다.
    print(f"[*] C-ECHO received from {event.assoc.requestor.ae_title}")
    return 0x0000

def handle_store(event, data_dir, dict_uid_lasttime):
    """Handles incoming C-STORE requests."""
    ds = event.dataset
    ds.file_meta = event.file_meta
    dict_uid_lasttime[ds.StudyInstanceUID] = time.time()
    ## data_uid_time_dict로 위의 변수명 바꾸기

    Dicom_DIR = data_dir / (ds.StudyInstanceUID)
    if not Dicom_DIR.exists():
        Dicom_DIR.mkdir(exist_ok=True, parents=True) 
    
    fpath = Dicom_DIR / f"{ds.SOPInstanceUID}.dcm"
    ds.save_as(fpath, write_like_original=False)
    print(f"[+] Received: {fpath}")

    return 0x0000

