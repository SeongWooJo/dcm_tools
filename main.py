from utils.nifti2dicom import nifti2dicom_1file

def main():
    print("Hello from dcm-tools!")


if __name__ == "__main__":
    nifti2dicom_1file(in_dir=r"C:\Users\SeongWoo\Downloads\D\S001_LYS_image_D_1.0.nii.gz", out_dir=r"C:\Users\SeongWoo\Desktop\my_tools\dcm_tools\output")
