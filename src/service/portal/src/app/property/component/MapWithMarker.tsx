import { APIProvider, Map, AdvancedMarker } from '@vis.gl/react-google-maps';

import { Circle } from '@/app/property/component/MapComponents/Circle';
import {
  CoffeeOutlined,
  EmojiEvents,
  FitnessCenter,
  GavelOutlined,
  HouseOutlined,
  ParkOutlined,
} from '@mui/icons-material';

// Define the enum MapType
const MapType = {
  COFFEE_SHOP: 'COFFEE_SHOP',
  PARK: 'PARK',
  SCHOOL: 'SCHOOL',
  GYM: 'GYM',
  CRIME: 'CRIME',
};

// Correct the POITypeToIcon object by using MapType enum values as keys
const POITypeToIcon = {
  [MapType.COFFEE_SHOP]: CoffeeOutlined,
  [MapType.PARK]: ParkOutlined,
  [MapType.SCHOOL]: EmojiEvents,
  [MapType.GYM]: FitnessCenter,
  [MapType.CRIME]: GavelOutlined,
};

type POI = {
  name: string;
  lat: number;
  lng: number;
  type: typeof MapType;
};

const WALKING_DISTANCE_KM_TIME = [
  { time: 5, km: 0.375 },
  { time: 10, km: 0.75 },
  { time: 15, km: 1.125 },
  { time: 30, km: 2.25 },
];

interface MapProps {
  house_lat: number;
  house_long: number;
  house_price?: string;
  show_walking_circles?: boolean;
  pois?: POI[];
  selectedPOIIndex?: number;
}

const addKmToLatLng = (
  lat: number,
  lng: number,
  latKm: number,
  lngKm: number,
) => {
  const latChange = latKm / 111; // 1 degree of latitude is roughly 111 km
  const lngChange = lngKm / (111 * Math.cos((lat * Math.PI) / 180)); // Adjust for longitude based on latitude

  const newLat = lat + latChange;
  const newLng = lng + lngChange;

  return { newLat, newLng };
};

const MapWithMarker = (mapProps: MapProps) => {
  return (
    <APIProvider apiKey={'AIzaSyDaSazZZPbidUh7MGidpUNrjjj-zGBKShU'}>
      <Map
        className={'h-96 w-full rounded-lg'}
        defaultCenter={{ lat: mapProps.house_lat, lng: mapProps.house_long }}
        defaultZoom={15.5}
        mapId={'739af084373f96fe'}
      >
        {/* House Marker */}
        <AdvancedMarker
          position={{ lat: mapProps.house_lat, lng: mapProps.house_long }}
        >
          {/*Black circle with house symbol */}
          <div
            className={
              'flex h-10 w-10 items-center justify-center rounded-full bg-beenition-dark_blue text-center'
            }
          >
            <HouseOutlined className={'text-beenition-white'} />
          </div>
        </AdvancedMarker>

        {/* Walking Circles */}
        {mapProps.show_walking_circles &&
          WALKING_DISTANCE_KM_TIME.map((circle, index) => (
            <div className={`group`}>
              <Circle
                key={index}
                center={{ lat: mapProps.house_lat, lng: mapProps.house_long }}
                radius={circle.km * 1000}
                strokeColor={'#000'}
                strokeOpacity={1}
                fillOpacity={0}
              />
            </div>
          ))}

        {/* Label walking Circles */}
        {mapProps.show_walking_circles &&
          WALKING_DISTANCE_KM_TIME.map((circle, index) => {
            // Calculate the position of the label
            const { newLat, newLng } = addKmToLatLng(
              mapProps.house_lat,
              mapProps.house_long,
              circle.km,
              0,
            );

            return (
              <AdvancedMarker
                key={index}
                position={{ lat: newLat, lng: newLng }}
              >
                <div
                  className={
                    'flex items-center justify-center rounded-full bg-beenition-dark_blue p-3 text-center align-middle text-3xl'
                  }
                >
                  <p className={'text-xs text-beenition-white'}>
                    {circle.time} min walk
                  </p>
                </div>
              </AdvancedMarker>
            );
          })}

        {/* POI Markers */}
        {mapProps?.pois?.map((poi, index) => {
          const Icon = POITypeToIcon[poi.type];

          return (
            <AdvancedMarker
              position={{ lat: poi.lat, lng: poi.lng }}
              key={index}
            >
              {/*Black circle with house symbol */}
              <div
                className={
                  'flex h-10 w-10 items-center justify-center rounded-full bg-beenition-dark_blue text-center align-middle'
                }
              >
                {/*<CoffeeOutlined className={'text-beenition-white'}/>*/}
                <Icon className={'text-beenition-white'} />
              </div>
            </AdvancedMarker>
          );
        })}
      </Map>
    </APIProvider>
  );
};

export default MapWithMarker;
export { MapType };
