from shapely.geometry import Polygon, MultiPolygon
import numpy as np
import fiona
import fiona.crs


class PixelPolygons:

    def __init__(self, shapefile, delta, geo_column = 'geometry'):
        #np.set_printoptions(precision=12)
        self.df = fiona.open(
            shapefile,
            "r",
            crs="epsg:4326",
            driver="ESRI Shapefile"
        )
        self.geo_column = geo_column
        self.delta = delta
        
    def split_polygon(self, shapefile_name, indexes, reference):
        schema = {'geometry': 'Polygon', 'properties': {'masks': 'int'} }
        wgs84 = fiona.crs.from_epsg(4326)
        with fiona.open(
            shapefile_name,
            'w',
            crs=wgs84,
            driver='ESRI Shapefile',
            schema=schema
        ) as output:
            self.df = list(self.df)
            for item in indexes:
                bounds = self.df[item]["geometry"]["coordinates"][0]
                x_sub_coords = np.linspace(bounds[1][0], bounds[0][0], self.delta+1)
                y_sub_coords = np.linspace(bounds[3][1], bounds[0][1], self.delta+1)
                coord = []
                for j in range(len(y_sub_coords)-1):
                    for i in range(len(x_sub_coords)-1):
                        coord.append((x_sub_coords[i], y_sub_coords[j]))
                        coord.append((x_sub_coords[i+1], y_sub_coords[j]))
                        coord.append((x_sub_coords[i+1], y_sub_coords[j+1]))
                        coord.append((x_sub_coords[i], y_sub_coords[j+1]))
                        point = {'type': 'Polygon', 'coordinates': [coord]}
                        properties = {"masks": int(reference[item,i,j,0])}
                        output.write({'geometry': point, 'properties': properties})
                        coord = []
                print(item, end="...", flush=True)
