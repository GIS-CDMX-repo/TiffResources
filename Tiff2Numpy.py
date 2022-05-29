import rasterio
import numpy as np
import os

class Tiff2Numpy:
	"""docstring for Tiff2Raster"""
	def __init__(self, path='.'):
		self.path = path


	def convert(self, name):
		rasters = os.listdir(f"{self.path}/raster")
		numpy_rasters = []
		for raster in rasters:
			with rasterio.open(f"{self.path}/raster/{raster}",'r') as ds:
				numpy_rasters.append(ds.read())
		numpy_rasters = np.moveaxis(numpy_rasters, 1, 3)
		np.save(f"{self.path}/{name}", numpy_rasters, allow_pickle=True)