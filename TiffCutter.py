import rasterio
from rasterio.transform import from_origin
import numpy as np
from random import randint
import os
from shapely.geometry import Polygon, box
import geopandas as gpd
import pandas as pd

class TiffCutter:
	""" cuts a tif file into n-squares from delta size and saves them
		on a specific directory
		params:
			delta: size of squares
			skip: total pixels to skip
			directory: name of the directory to store the resultant tiffs
			tiffMap: resultant mapped tiff of all squares
			bands: list of bands that are going to be used, if empty will use all bands
			nodata: sets the value that will be used to fill-up the nodata values
			shapefile: if True, it will store the shapefile in the target directory
			shapefile_name: name of the resulting shapefile
			target_dir: target directory where the files are going to be stored
	"""
	def __init__(
		self,
		delta: int = 20,
		skip: int = 20,
		directory: str = '.',
		tiffMap: str = 'raster_map.tif',
		bands: list = [],
		nodata: float = np.nan,
		shapefile: bool = False,
		shapefile_name: str = 'coordinates',
		target_dir: str = 'resources'
	):
		self.delta = delta
		self.skip = skip
		self.directory = directory
		self.tiffMap = tiffMap
		self.bands = bands
		self.nodata = nodata
		self.shapefile = shapefile
		self.shapefile_name = shapefile_name
		self.df = pd.DataFrame(columns=['geometry'])
		self.raster_num = 0
		self.target_dir = target_dir

	def __check_all_bands(self, col):
		if np.isnan(self.nodata):
			for channel in col:
				if np.isnan(channel):
					return True
			return False
		else:
			for channel in col:
				if channel == self.nodata:
					return True
			return False

	def __write_shapefile(self, new_image):
		poly = box(*new_image.bounds)
		df1 = pd.DataFrame({'geometry': poly}, index=[0])
		self.df = pd.concat([self.df,df1], axis=0, ignore_index=True)

	def __save_raster(self, raster_image, ds, y, x):
		x0, y0 = ds.transform[2], ds.transform[5]
		sizex = ds.transform[0]
		sizey = ds.transform[4]
		xf = x0 + (sizex*x)
		yf = y0 + (sizey*y)
		transform = from_origin(xf,yf,sizex,sizex)
		new_image = rasterio.open(
			f"{self.directory}/raster_{self.raster_num}.tif",
			'w',
			driver="GTiff",
			width=self.delta,
			height=self.delta,
			count=len(ds.indexes),
			nodata=np.nan,
			dtype=np.float64,
			transform=transform
		)
		self.raster_num += 1
		if self.shapefile:
			self.__write_shapefile(new_image)
		new_image.write(raster_image)
		new_image.close()

	def __cut_image(self, sub_matrix, ds, y, x):
		for i in range(sub_matrix.shape[1]):
			for j in range(sub_matrix.shape[2]):
				if self.__check_all_bands(sub_matrix[:,j,i]):
					return False
		self.__save_raster(sub_matrix, ds, y, x)
		return True

	def __color_square(self, sub_matrix, bands):
		for i in range(sub_matrix.shape[1]):
			sub_matrix[:,0,i] = [
				randint(0, 255) for k in range(bands)
			]
		for i in range(sub_matrix.shape[1]):
			sub_matrix[:,self.delta-1,i] = [
				randint(0, 255) for k in range(bands)
			]
		for j in range(sub_matrix.shape[2]):
			sub_matrix[:,j,0] = [
				randint(0, 255) for k in range(bands)
			]
		for j in range(sub_matrix.shape[2]):
			sub_matrix[:,j,self.delta-1] = [
				randint(0, 255) for k in range(bands)
			]

	def __check_directory(self):
		if not os.path.exists(self.directory):
			os.makedirs(self.directory)
		if not os.path.exists(self.target_dir):
			os.makedirs(self.target_dir)


	def cut(self, ds):
		self.__check_directory()
		image_cpy = rasterio.open(
			f"{self.target_dir}/{self.tiffMap}",
			'w',
			driver="GTiff",
			width=ds.width,
			height=ds.height,
			count=len(ds.indexes),
			nodata=np.nan,
			dtype=np.float64,
			transform=ds.transform
		)
		if len(self.bands) == 0:
			image_array = ds.read()
			amount_bands_used = len(ds.indexes)
		else:
			image_array = ds.read(self.bands)
			amount_bands_used = len(self.bands)
		image_array_cpy = np.copy(image_array)
		for i in range(0, ds.width, self.skip):
			for j in range(0, ds.height, self.skip):
				if (
				(i+self.delta)<=ds.width and
					(j+self.delta)<=ds.height
				):
					if self.__cut_image(
							image_array[:,j:j+self.delta,i:i+self.delta],
							ds,
							j,
							i
						):
						self.__color_square(
							image_array_cpy[:,j:j+self.delta, i:i+self.delta],
							amount_bands_used
						)
		image_cpy.write(image_array_cpy)
		image_cpy.close()
		if self.shapefile:
			gdf = gpd.GeoDataFrame(self.df,geometry='geometry')
			gdf.to_file(f"{self.target_dir}/{self.shapefile_name}.shp", crs=ds.meta["crs"])
