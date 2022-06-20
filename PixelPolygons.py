import geopandas as gpd
from shapely.geometry import Polygon, MultiPolygon
import numpy as np


class PixelPolygons:

	def __init__(self, shapefile, delta, geo_column = 'geometry'):
		np.set_printoptions(precision=12)
		self.df = gpd.read_file(shapefile)
		self.geo_column = geo_column
		self.delta = delta

	def __save_shapefile(self, shapefile_name, multipoly):
		geo_df = gpd.GeoDataFrame(geometry=multipoly)
		geo_df.to_file(shapefile_name)

	def split_polygon(self, shapefile_name):
		multipoly = []
		for item in range(len(self.df)):
			bounds = list(self.df.loc[item,self.geo_column].exterior.coords)
			x_sub_coords = np.linspace(bounds[1][0], bounds[0][0], self.delta+1)
			y_sub_coords = np.linspace(bounds[3][1], bounds[0][1], self.delta+1)

			coord = []
			polygons = []

			for j in range(len(y_sub_coords)-1):
				for i in range(len(x_sub_coords)-1):
					coord.append((x_sub_coords[i], y_sub_coords[j]))
					coord.append((x_sub_coords[i+1], y_sub_coords[j]))
					coord.append((x_sub_coords[i+1], y_sub_coords[j+1]))
					coord.append((x_sub_coords[i], y_sub_coords[j+1]))
					polygons.append(Polygon(coord))
					coord = []
			multipoly.append(MultiPolygon(polygons))
			print(item, end="...", flush=True)
		self.__save_shapefile(shapefile_name, multipoly)
