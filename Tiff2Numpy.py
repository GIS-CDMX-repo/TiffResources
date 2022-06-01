import rasterio
import numpy as np
import os

class Tiff2Numpy:
	"""Tiff2Numpy allows rapid conversion of GeoTIFF
	images into a single numpy file.
	"""

	def __init__(self, path='.'):
		self.path = path

	def convert_2_nyxb(self, name):
		"""Cuts the n GeoTIFF images in path and saves a numpy
		file with the data in the format of (n, y, x, bands)

		Args:
			name: This is how the resulting numpy file will be named
		
		"""
		rasters = os.listdir(self.path)
		numpy_rasters = []
		for raster in rasters:
			if raster.endswith(".tif"):
				with rasterio.open(f"{self.path}/{raster}",'r') as ds:
					numpy_rasters.append(ds.read())
		numpy_rasters = np.moveaxis(numpy_rasters, 1, 3)
		np.save(f"resources/{name}", numpy_rasters, allow_pickle=True)

	def convert_2_nbyx(self, name):
		"""Cuts the n GeoTIFF images in path and saves a numpy
		file with the data in the format of (n, bands, y, x)

		Args:
			name: This is how the resulting numpy file will be named
		
		"""
		rasters = os.listdir(self.path)
		numpy_rasters = []
		for raster in rasters:
			if raster.endswith(".tif"):
				with rasterio.open(f"{self.path}/{raster}",'r') as ds:
					numpy_rasters.append(ds.read())
		np.save(f"resources/{name}", numpy_rasters, allow_pickle=True)
