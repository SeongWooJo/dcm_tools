import os
import SimpleITK as sitk
import pydicom
from collections import defaultdict

def convert_dicom_to_nifti(dicom_root_dir, output_dir):
    # 1. 시리즈별로 DICOM 파일 경로 그룹화
    series_groups = defaultdict(list)
    
    print("스캐닝 중: DICOM 파일을 분석합니다...")
    
    for root, _, files in os.walk(dicom_root_dir):
        for file in files:
            file_path = os.path.join(root, file)
            try:
                # 헤더만 빠르게 읽어서 SeriesInstanceUID 확인
                ds = pydicom.dcmread(file_path, stop_before_pixels=True)
                series_uid = ds.SeriesInstanceUID
                series_groups[series_uid].append(file_path)
            except Exception:
                continue

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # 2. SimpleITK를 사용하여 시리즈별 변환
    reader = sitk.ImageSeriesReader()
    
    for series_uid, file_paths in series_groups.items():
        try:
            # 첫 번째 파일에서 Series Description 추출
            sample_ds = pydicom.dcmread(file_paths[0])
            series_desc = sample_ds.get("SeriesDescription", "Unknown_Series")
            
            # 파일명 세척 (특수문자 제거)
            safe_desc = "".join([c for c in series_desc if c.isalnum() or c in (' ', '_', '-')]).strip()
            safe_desc = safe_desc.replace(" ", "_")
            
            print(f"변환 중: {series_desc} (파일 수: {len(file_paths)})")

            # SimpleITK는 파일 경로 리스트를 직접 입력받을 수 있음
            # 단, 슬라이스 순서 정렬이 중요하므로 정렬된 경로를 넣어줌
            ordered_file_names = reader.GetGDCMSeriesFileNames(os.path.dirname(file_paths[0]), series_uid)
            
            reader.SetFileNames(ordered_file_names)
            image = reader.Execute()

            # NIfTI 저장 (.nii.gz 확장자면 자동 압축)
            output_file_path = os.path.join(output_dir, f"{safe_desc}.nii.gz")
            sitk.WriteImage(image, output_file_path)
            
        except Exception as e:
            print(f"오류 발생 ({series_uid}): {e}")
