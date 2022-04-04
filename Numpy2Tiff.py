import rasterio
import numpy as np
import geopandas as gpd
from rasterio.transform import from_origin
from osgeo import gdal
import os
import glob
import subprocess

class Numpy2Tiff:
	def __init__(self,
		directory,
		shapefile,
		geo_column,
		delta,
		pixel_size
	):
		self.directory = directory
		self.shapefile = shapefile
		self.delta = delta
		self.pixel_size = pixel_size
		self.geo_column = geo_column

	def __save_raster(self, x, y, raster_num, raster):
		transform = from_origin(x,y,self.pixel_size,self.pixel_size)
		new_image = rasterio.open(
			f"{self.directory}/raster_{raster_num}.tif",
			'w',
			driver="GTiff",
			width=self.delta,
			height=self.delta,
			count=raster.shape[0],
			nodata=np.nan,
			dtype=np.float64,
			transform=transform
		)
		new_image.write(raster)
		new_image.close()

	def __check_directory(self):
		if not os.path.exists(self.directory):
			os.makedirs(self.directory)

	def convert(self, numpy_array):
		df = gpd.read_file(self.shapefile)
		numpy_array = np.moveaxis(numpy_array, 3, 1)
		self.__check_directory()
		for index in range(len(numpy_array)):
			y = df.iloc[index][self.geo_column].exterior.coords.xy[1][2]
			x = df.iloc[index][self.geo_column].exterior.coords.xy[0][2]
			self.__save_raster(x, y, index, numpy_array[index])