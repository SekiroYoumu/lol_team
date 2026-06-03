import tifffile as tiff
import numpy as np

arr = tiff.imread("./input/pfdt-am.tiff")

print(arr.shape)
print(arr.dtype)
print(np.unique(arr, return_counts=True))
