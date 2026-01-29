import pydicom
import SimpleITK as sitk

def check_missing_by_instance(dicom_files):
    slices = [pydicom.dcmread(f) for f in dicom_files]
    inst = sorted(int(s.InstanceNumber) for s in slices)
    
    for i in range(len(inst)-1):
        if inst[i+1] != inst[i] + 1:
            print(f"between {inst[i]}, {inst[i+1]} have missing insance")
            return True

    return False

def check_valid_dcm(Dicom_DIR : str):
    valid = True

    series_ids = sitk.ImageSeriesReader.GetGDCMSeriesIDs(Dicom_DIR)
    for i, s_num in enumerate(series_ids):
        dicom_files = sitk.ImageSeriesReader.GetGDCMSeriesFileNames(Dicom_DIR, s_num)
        if check_missing_by_instance(dicom_files):
            print(f"{Dicom_DIR} : {s_num} series have missing instance")
            valid=False
    return valid