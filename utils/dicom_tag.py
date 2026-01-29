import SimpleITK as sitk
import os
import pydicom

def export_dicom_tags_with_pydicom(dicom_dir, output_txt_path):
    files = [os.path.join(dicom_dir, f) for f in os.listdir(dicom_dir) 
             if os.path.isfile(os.path.join(dicom_dir, f))]
    
    if not files: return

    # DICOM 파일 읽기
    ds = pydicom.dcmread(files[0])

    with open(output_txt_path, 'w', encoding='utf-8') as f:
        f.write(f"=== DICOM Metadata Report (via pydicom) ===\n")
        f.write(f"File: {os.path.basename(files[0])}\n\n")

        # ds.iterall()을 사용하면 모든 태그(프라이빗 포함)를 순회합니다.
        for element in ds:
            # 태그 주소, 이름, 값을 보기 좋게 포맷팅
            tag = str(element.tag)  # (0010, 0010) 형식
            name = element.name      # "Patient's Name" 형식
            value = element.value
            
            f.write(f"{tag} {name:<30} : {value}\n")

    print(f"✅ pydicom 리포트 생성 완료: {output_txt_path}")

    return ds

def update_dir_dicom_metadata(input_dir, output_dir, tag_dict):
    """
    input_dir: 원본 DICOM 파일들이 있는 폴더
    output_dir: 수정된 파일이 저장될 폴더
    tag_dict: { "태그": "값" } 딕셔너리
    """
    # 출력 폴더 생성
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # 1. 파일 목록 가져오기 (하위 폴더 포함)
    dicom_files = []
    for root, _, files in os.walk(input_dir):
        for file in files:
            # 확장자가 없거나 .dcm인 파일들 탐색
            dicom_files.append(os.path.join(root, file))

    print(f"총 {len(dicom_files)}개의 파일을 처리합니다.")

    # 2. 메타데이터 수정 반복
    reader = sitk.ImageFileReader()
    writer = sitk.ImageFileWriter()
    writer.KeepOriginalImageUIDOn() # 원본 UID 유지 (일괄 수정 시 보통 유지함)

    for file_path in dicom_files:
        try:
            # 파일별 상대 경로 유지 (하위 폴더 구조 복사)
            rel_path = os.path.relpath(file_path, input_dir)
            save_path = os.path.join(output_dir, rel_path)
            os.makedirs(os.path.dirname(save_path), exist_ok=True)

            # DICOM 읽기
            reader.SetFileName(file_path)
            reader.LoadPrivateTagsOn()
            image = reader.Execute()

            # 태그 수정 루프
            for tag, value in tag_dict.items():
                formatted_tag = tag.replace(",", "|").strip()
                image.SetMetaData(formatted_tag, str(value))

            # 저장
            writer.SetFileName(save_path)
            writer.Execute(image)
            
        except Exception as e:
            print(f"실패: {file_path} | 사유: {e}")

    print(f"✅ 모든 작업이 완료되었습니다. 결과물 위치: {output_dir}")