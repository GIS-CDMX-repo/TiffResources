import rasterio
import numpy as np
import os
import re

class Tiff2Numpy:
	"""Tiff2Numpy allows rapid conversion of GeoTIFF
	images into a single numpy file.
	"""

	def __init__(self, path_to_imgs='.', path_to_numpy='./resources'):
		self.path_to_imgs = path_to_imgs
		self.path_to_numpy = path_to_numpy


	def __is_numeric(self, character):
		""" Check if the input character is a an integer and cast it
		otherwise return it as string.

		Args:
			character: input string to convert to integer
		"""
		try:
			return(int(character))
		except ValueError:
			return(character)

	def __numeric_sort(self, name):
		"""sort the filename by the characters and then for the numeric segment

		Args:
			name: name of the file to split in strings and numbers
		"""
		return [ self.__is_numeric(c) for c in re.split("([0-9]+)", name)]

	def convert_2_nyxb(self, name):
		"""Cuts the n GeoTIFF images in path and saves a numpy
		file with the data in the format of (n, y, x, bands)

		Args:
			name: This is how the resulting numpy file will be named
		"""
		rasters = os.listdir(self.path_to_imgs)
		numpy_rasters = []
		rasters = sorted(rasters, key=self.__numeric_sort)
		for raster in rasters:
			if raster.endswith(".tif"):
				with rasterio.open(f"{self.path_to_imgs}/{raster}",'r') as ds:
					numpy_rasters.append(ds.read())
		numpy_rasters = np.moveaxis(numpy_rasters, 1, 3)
		np.save(f"{self.path_to_numpy}/{name}", numpy_rasters, allow_pickle=True)

	def convert_2_nbyx(self, name):
		"""Cuts the n GeoTIFF images in path and saves a numpy
		file with the data in the format of (n, bands, y, x)

		Args:
			name: This is how the resulting numpy file will be named
		"""
		rasters = os.listdir(self.path_to_imgs)
		numpy_rasters = []
		rasters = sorted(rasters, key=self.__numeric_sort)
		for raster in rasters:
			if raster.endswith(".tif"):
				with rasterio.open(f"{self.path_to_imgs}/{raster}",'r') as ds:
					numpy_rasters.append(ds.read())
		np.save(f"{self.path_to_numpy}/{name}", numpy_rasters, allow_pickle=True)

	def convert_2_nbyx_npz(self, name):
		"""Cuts the n GeoTIFF images in path and saves a numpy
		file with the data in the format of (n, bands, y, x) in a .npz format

		Args:
			name: This is how the resulting npz file will be named
		"""
		rasters = os.listdir(self.path_to_imgs)
		npz_rasters = {}
		rasters = sorted(rasters, key=self.__numeric_sort)
		for raster in rasters:
			if raster.endswith(".tif"):
				with rasterio.open(f"{self.path_to_imgs}/{raster}",'r') as ds:
					npz_rasters[raster]= ds.read()
		np.savez(f"{self.path_to_numpy}/{name}.npz", **npz_rasters)
