import SimpleITK as sitk
import os
import time
import uuid
from pathlib import Path

def create_225_uid():
    # UUID4 (랜덤) 생성 후 10진수 문자열로 변환
    suffix = str(int(uuid.uuid4().hex, 16))
    
    # 2.25와 결합 (전체 64자 이내인지 확인은 필수)
    uid = "2.25." + suffix
    return uid[:64] # 만약의 경우를 대비해 64자로 자름

def writeSlices(series_tag_values, new_img, i, out_dir, start_num):
    image_slice = new_img[:,:,i-start_num]
    writer = sitk.ImageFileWriter()
    writer.KeepOriginalImageUIDOn()

    # Tags shared by the series.
    list(map(lambda tag_value: image_slice.SetMetaData(tag_value[0], tag_value[1]), series_tag_values))

    # Slice specific tags.
    image_slice.SetMetaData("0008|0012", time.strftime("%Y%m%d")) # Instance Creation Date
    image_slice.SetMetaData("0008|0013", time.strftime("%H%M%S")) # Instance Creation Time

    # Setting the type to CT preserves the slice location.
    image_slice.SetMetaData("0008|0060", "CT")  # set the type to CT so the thickness is carried over

    # (0020, 0032) image position patient determines the 3D spacing between slices.
    image_slice.SetMetaData("0020|0032", '\\'.join(map(str,new_img.TransformIndexToPhysicalPoint((0,0,i))))) # Image Position (Patient)
    image_slice.SetMetaData("0020|0013", str(i - start_num)) # Instance Number

    # Write to the output directory and add the extension dcm, to force writing in DICOM format.
    writer.SetFileName(os.path.join(out_dir,'slice' + str(i).zfill(4) + '.dcm'))
    writer.Execute(image_slice)


def nifti2dicom_study(
        in_dir, 
        out_dir,
        ):
    """
    This function is to convert only one nifti file into dicom series

    `nifti_dir`: the path to the one nifti file
    `out_dir`: the path to output
    """

    org_root = create_225_uid() ## uid 중 org_root / suffix 중 org_root를 고유하게 생성    
    os.makedirs(out_dir, exist_ok=True)

    start_slice = 0
    for series_number, file_path in enumerate(Path(in_dir).iterdir()):
        modification_time = time.strftime("%H%M%S")
        modification_date = time.strftime("%Y%m%d")

        suffix = modification_date + ".1" + str(series_number) + modification_time
        new_img = sitk.ReadImage(file_path)
        direction = new_img.GetDirection()
        series_tag_values = [("0008|0031",modification_time), # Series Time
                    ("0008|0021",modification_date), # Series Date
                    ("0008|0008","DERIVED\\SECONDARY"), # Image Type
                    ("0020|000e", org_root+suffix), # Series Instance UID
                    ("0020|000d", org_root), # Study Instance UID
                    ("0020|0037", '\\'.join(map(str, (direction[0], direction[3], direction[6],# Image Orientation (Patient)
                                                        direction[1],direction[4],direction[7])))),
                    ("0020|0011", str(series_number)),  ## Series Number
                    ("0008|103e", "Created-Pycad")] # Series Description

        # Write slices to output directory
        end_slice = start_slice + new_img.GetDepth()
        print(f"serires number : {series_number} = {file_path}, slice range : {start_slice} ~ {end_slice - 1}")
        list(map(lambda i: writeSlices(series_tag_values, new_img, i, out_dir, start_slice), range(start_slice, end_slice)))
        start_slice = end_slice
