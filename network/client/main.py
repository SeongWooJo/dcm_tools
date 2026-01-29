import os
from pynetdicom import AE
from pydicom import dcmread
from pynetdicom import AE, StoragePresentationContexts

def send_dicom_dir_to_server(server_ip, server_port, server_aet, my_aet, dicom_dir):
    """
    특정 폴더 내의 모든 DICOM 파일을 C-STORE 서비스를 통해 서버로 전송합니다.
    """
    ae = AE(ae_title=my_aet)
    
    # 1. 전송할 파일들의 종류(SOP Class)를 파악하여 컨텍스트에 추가해야 합니다.
    ae.requested_contexts = StoragePresentationContexts

    # 2. 서버와 연결 시도
    assoc = ae.associate(server_ip, server_port, ae_title=server_aet)
    
    if assoc.is_established:
        print(f"[*] Connected to {server_aet} ({server_ip}:{server_port})")
        
        # 3. 폴더 내 파일 순회
        for root, _, files in os.walk(dicom_dir):
            for file in files:
                file_path = os.path.join(root, file)
                try:
                    # DICOM 파일 읽기
                    ds = dcmread(file_path)
                    
                    # 4. 서버로 전송 (C-STORE 요청)
                    status = assoc.send_c_store(ds)
                    
                    if status.Status == 0x0000:
                        print(f"[Success] Sent: {file}")
                    else:
                        print(f"[Error] Failed to send {file}. Status: {status.Status}")
                        
                except Exception as e:
                    print(f"[Skip] {file} is not a valid DICOM file: {e}")
        
        # 5. 모든 전송 완료 후 연결 해제
        assoc.release()
        print("[*] All transfers completed and association released.")
    else:
        print("❌ Association failed. Check your IP/Port/AE Title.")