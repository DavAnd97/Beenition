'use client';

import React, { useEffect, useState } from 'react';
import Loading from '@/app/component/Loading';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import { useRouter } from 'next/navigation';
import { ScoreDisplay } from '@/app/component/Score';
import MiniPhotoGallery from '@/app/property/component/MiniPhotoGallery';
import Container from '@/app/component/Container';
import { Button, List, ListItem, NativeSelect } from '@mui/material';
import {
  BathroomOutlined,
  BedOutlined,
  CoffeeOutlined,
  EmojiEvents,
  GavelOutlined,
  MosqueOutlined,
  ParkOutlined,
  ShowChart,
} from '@mui/icons-material';
import Collapsable from '@/app/property/component/Collapsable';
import MapWithMarker, { MapType } from '@/app/property/component/MapWithMarker';
import { PieChart } from '@mui/x-charts/PieChart';
import PropertyHistoryTimeline from '@/app/property/component/PropertyHistoryTimeline';
import { LocalizationProvider } from '@mui/x-date-pickers';
import { AdapterDayjs } from '@mui/x-date-pickers/AdapterDayjs';
import client from '@/app/client';
import {
  getSearchV1GetGet,
  GetSearchV1GetGetResponse,
  SchoolSchemaResponse,
  SearchSchoolSchoolV1SchoolPostResponse,
  SearchCrimeCrimeV1CrimePostResponse,
  GetPoiPoiV1PoiPostResponse,
  searchCrimeCrimeV1CrimePost,
  searchSchoolSchoolV1SchoolPost,
  getOffstedRatingPdfSchoolV1SchoolGetOffstedRatingPost,
  getPoiPoiV1PoiPost,
} from '@/app/api';
import { DateTime } from 'luxon';

type PropertyScore = {
  name: string;
  value: string | number;
  icon: React.ReactNode;
  postfix?: string;
};

type EPCDetail = {
  lastUpdated: string;
  currentRating: string;
  potentialRating: string;
  recommendations: { name: string; cost: string }[];
};

type NearbyPlace = {
  name: string;
  value: number;
  icon: React.ReactNode;
};

type SchoolDetail = {
  ofstedRating: string;
  inspectionDate: string;
  capacity: number;
  religion: string;
  specialNeeds: string;
  numberOfBoys: number;
  numberOfGirls: number;
};

type BroadbandDeal = { speed: string; price: string };

type HistoricPrice = { price: string; year: string };

type CrimeRate = { label: string; value: number };

interface PropertyPageProps {
  params: Promise<{ id: string }>;
}

const PropertyPage: React.FC<PropertyPageProps> = ({ params }) => {
  const [property, setProperty] = useState<
    GetSearchV1GetGetResponse | undefined
  >();
  const [loading, setLoading] = useState(true);
  const [schools, setSchools] = useState<
    SearchSchoolSchoolV1SchoolPostResponse | undefined
  >();
  const [schoolLoading, setSchoolLoading] = useState(true);
  const [selectedSchool, setSelectedSchool] = useState<string | null>(null);
  const [schoolDetails, setSchoolDetails] = useState<
    SchoolDetail | undefined
  >();
  const [crimes, setCrimes] = useState<
    SearchCrimeCrimeV1CrimePostResponse | undefined
  >();
  const [crimesLoading, setCrimesLoading] = useState(true);
  const [crimeTime, setCrimeTime] = useState<number>(1);
  const [selectedCrime, setSelectedCrime] = useState<
    SearchCrimeCrimeV1CrimePostResponse | undefined
  >();
  const [pointOfInterest, setPointOfInterest] = useState<
    GetPoiPoiV1PoiPostResponse | undefined
  >(undefined);

  const router = useRouter();

  useEffect(() => {
    const fetchCrime = async () => {
      if (property) {
        try {
          const data = await searchCrimeCrimeV1CrimePost({
            client: client,
            body: {
              latitude: property.house?.location.latitude,
              longitude: property.house?.location.longitude,
              radius: 2000,
              since: DateTime.now().minus({ months: crimeTime }).toISO(),
            },
          });
          setSelectedCrime(data?.data);
        } catch (error) {
          console.error('Error fetching crimes:', error);
        }
      }
    };
    fetchCrime().catch(console.error);
  }, [crimeTime, property]);

  useEffect(() => {
    const fetchProperty = async () => {
      try {
        const propertyData = await params;
        const data = await getSearchV1GetGet({
          client: client,
          query: { id: decodeURIComponent(propertyData.id) },
        });
        setProperty(data?.data);
        setLoading(false);
      } catch (error) {
        console.error('Error fetching property:', error);
      }
    };
    fetchProperty().catch(console.error);
  }, [params]);

  useEffect(() => {
    const fetchSchools = async () => {
      if (property) {
        try {
          const data = await searchSchoolSchoolV1SchoolPost({
            client: client,
            body: {
              latitude: property.house?.location.latitude,
              longitude: property.house?.location.longitude,
              radius: 2000,
            },
          });
          setSchools(data?.data);
          setSchoolLoading(false);
        } catch (error) {
          console.error('Error fetching schools:', error);
        }
      }
    };
    fetchSchools().catch(console.error);
  }, [property]);

  useEffect(() => {
    const fetchCrimes = async () => {
      if (property) {
        try {
          const data = await searchCrimeCrimeV1CrimePost({
            client: client,
            body: {
              latitude: property.house?.location.latitude,
              longitude: property.house?.location.longitude,
              radius: 2000,
              since: DateTime.now().minus({ years: 1 }).toISO(),
            },
          });
          setCrimes(data?.data);
          setCrimesLoading(false);
        } catch (error) {
          console.error('Error fetching crimes:', error);
        }
      }
    };
    fetchCrimes().catch(console.error);
  }, [property]);

  useEffect(() => {
    const fetchPointOfInterest = async () => {
      if (property) {
        try {
          const data = await getPoiPoiV1PoiPost({
            client: client,
            body: {
              latitude: property.house?.location.latitude,
              longitude: property.house?.location.longitude,
              category: [],
              radius: 2000,
            },
          });
          setPointOfInterest(data?.data);
        } catch (error) {
          console.error('Error fetching point of interest:', error);
        }
      }
    };
    fetchPointOfInterest().catch(console.error);
  }, [property]);

  useEffect(() => {
    if (selectedSchool && schools) {
      const school = schools.find(
        (school) => school.school.id.value === selectedSchool,
      );
      if (school) {
        const rating = school?.latest_rating?.rating;
        if (rating) {
          setSchoolDetails({
            ofstedRating: rating?.toString(),
            inspectionDate:
              school.latest_rating?.date_of_inspection?.toString(),
            capacity: school.school.school_capacity,
            religion: school.school.religious_character,
            specialNeeds: school.school.sen1,
            numberOfBoys: school.school.number_of_boys,
            numberOfGirls: school.school.number_of_girls,
          });
        }
      }
    } else if (schools) {
      const school = schools[0];
      const rating = school?.latest_rating?.rating;
      if (rating) {
        setSchoolDetails({
          ofstedRating: rating?.toString(),
          inspectionDate: school.latest_rating?.date_of_inspection?.toString(),
          capacity: school.school.school_capacity,
          religion: school.school.religious_character,
          specialNeeds: school.school.sen1,
          numberOfBoys: school.school.number_of_boys,
          numberOfGirls: school.school.number_of_girls,
        });
      }
    }
  }, [selectedSchool, schools]);

  if (loading || !property) {
    return <Loading />;
  }

  const EPC_DETAILS: EPCDetail = {
    lastUpdated: `Last updated on ${property.house.updated_at}`,
    currentRating: `${property.house.epc_rating?.current_epc_rating}`,
    potentialRating: `${property.house.epc_rating?.potential_epc_rating}`,
    recommendations: [],
  };

  const SCHOOLS_OPTIONS: { value: string; label: string | null }[] = [];

  if (schools) {
    schools.forEach((school: SchoolSchemaResponse) => {
      SCHOOLS_OPTIONS.push({
        value: school.school.id.value,
        label: school.school.name,
      });
    });
  }

  // Sum POI based on category so categoriy: count
  const categoryCount: { [key: string]: number } = {};

  if (pointOfInterest) {
    pointOfInterest.forEach((poi) => {
      const category = poi.category;
      if (category) {
        categoryCount[category] = (categoryCount[category] || 0) + 1;
      }
    });
  }

  const nearby_places: NearbyPlace[] = Object.entries(categoryCount).map(
    ([category, count]) => ({
      name: category.replaceAll('_', ' '),
      value: count,
      icon: <CoffeeOutlined />,
    }),
  );

  // Order nearby places by count
  nearby_places.sort((a, b) => b.value - a.value);
  // Take the top 5 places
  nearby_places.splice(5);

  //     [
  //   { name: 'Coffee Shop', value: 5, icon: <CoffeeOutlined /> },
  //   { name: 'Places of worship', value: 1, icon: <MosqueOutlined /> },
  //   { name: 'Park', value: 1, icon: <ParkOutlined /> },
  // ];

  const ratingsCount: { [key: string]: number } = {};

  if (!schoolLoading && schools) {
    schools.forEach((school: SchoolSchemaResponse) => {
      const rating = school.latest_rating?.rating;
      if (rating) {
        const string_rating = String(rating);
        ratingsCount[string_rating] = (ratingsCount[string_rating] || 0) + 1;
      }
    });
  }

  const SCHOOLS_SCORES: PropertyScore[] = Object.entries(ratingsCount)
    .filter(([_, value]) => value > 0)
    .map(([rating, value]) => {
      let icon;
      switch (rating) {
        case 'Outstanding':
          icon = <EmojiEvents className={'text-orange-400'} />;
          break;
        case 'Good':
          icon = <EmojiEvents className={'text-orange-300'} />;
          break;
        case 'Requires improvement':
          icon = <EmojiEvents className={'text-red-200'} />;
          break;
        case 'Serious Weaknesses':
          icon = <EmojiEvents className={'text-red-400'} />;
          break;
        case 'Inadequate':
          icon = <EmojiEvents className={'text-black'} />;
          break;
        case 'Special Measures':
          icon = <EmojiEvents className={'text-purple-400'} />;
          break;
        default:
          icon = <EmojiEvents />;
      }
      return { name: rating, value, icon };
    });

  const BROADBAND_DEALS: BroadbandDeal[] = [
    { speed: '330mbps', price: '£35 p/m' },
    { speed: '330mbps', price: '£28 p/m' },
  ];

  const HISTORIC_PRICES: HistoricPrice = {
    price: '£209,150',
    year: '2021',
  };

  const CRIME_RATES: CrimeRate[] = [];

  if (crimes) {
    crimes.forEach((crime) => {
      const crimeRate = CRIME_RATES.find(
        (rate) => rate.label === crime.crime_type,
      );
      if (crimeRate) {
        crimeRate.value += 1;
      } else {
        CRIME_RATES.push({ label: crime.crime_type, value: 1 });
      }
    });
  }

  const crime_options = [
    { value: 1, label: 'Within a month' },
    { value: 3, label: 'Within 3 months' },
    { value: 6, label: 'Within 6 months' },
    { value: 12, label: 'Within 1 year' },
  ];

  const PROPERTY_SCORES: PropertyScore[] = [
    { name: 'bedroom', value: property.house.bedrooms, icon: <BedOutlined /> },
    {
      name: 'bathroom',
      value: property.house.bathrooms,
      icon: <BathroomOutlined />,
    },
  ];

  const images = property.images;
  if (property.epc_rating_image) {
    images.push(property.epc_rating_image);
  }
  if (property.floorplan_image) {
    images.push(property.floorplan_image);
  }

  let duration = '';

  switch (property.house.payment_duration) {
    case 'monthly':
      duration = 'PCM';
      break;
    case 'weekly':
      duration = 'PW';
      break;
    case 'yearly':
      duration = 'PA';
      break;
    case 'one_off':
      duration = '';
      break;
    default:
      duration = '';
  }

  return (
    <LocalizationProvider dateAdapter={AdapterDayjs}>
      <Container
        className="flex cursor-pointer items-center"
        onClick={() => router.back()}
      >
        <ArrowBackIcon className="mr-2 text-beenition-green" />
      </Container>

      <Container>
        <MiniPhotoGallery images={images} />
      </Container>

      <Container className={'flex flex-wrap gap-5'}>
        <div className={'w-full sm:flex-1 md:flex-[3]'}>
          <div>
            <p className={'text-base uppercase text-beenition-gray'}>
              {property.house.created_at
                ? DateTime.fromISO(property.house.created_at)
                    .toUTC()
                    .toRelative({ base: DateTime.utc() })
                : ''}
            </p>
            <h1 className="text-2xl text-beenition-black">
              £{property.house.price?.toLocaleString()} {duration}
            </h1>
            <p className="text-beenition-black">
              {property.house.address.street
                ? property.house.address.street
                : ''}{' '}
              {property.house.address.town_city}{' '}
              {property.house.address.postcode}
            </p>
          </div>
          <div
            className={
              'flex flex-wrap gap-10 sm:justify-around md:justify-between'
            }
          >
            {PROPERTY_SCORES.map((score, index) => (
              <ScoreDisplay key={index} className={'w-1/5'} score={score} />
            ))}
          </div>
        </div>
        <div className={'flex w-full flex-col gap-3 sm:flex-1 md:flex-[2]'}>
          <div className="flex items-center justify-center">
            <img
              src={property.agent_logo}
              alt={property.agent.name}
              className="h-20 w-full object-contain"
            />
          </div>
          <div className={'flex justify-between gap-3'}>
            <Button
              variant={'contained'}
              className={'flex-1 bg-beenition-dark_blue text-beenition-white'}
            >
              Add to collection
            </Button>
            <Button
              variant={'contained'}
              className={'flex-1 bg-beenition-dark_blue text-beenition-white'}
            >
              Share Property
            </Button>
          </div>
          <Button
            variant={'contained'}
            className={'flex-1 bg-beenition-dark_blue text-beenition-white'}
          >
            View Property
          </Button>
          <Button
            variant={'contained'}
            className={'flex-1 bg-beenition-dark_blue text-beenition-white'}
            onClick={() => {
              window.open(`tel:${property.agent?.phone_contact}`);
            }}
          >
            Contact Agent
          </Button>
        </div>
      </Container>

      <Container className={'flex flex-wrap gap-5'}>
        <Collapsable
          isCollapsed={false}
          title={'Description'}
          className={'p-3'}
        >
          <p className={'text-base'}>{property.house?.description}</p>
        </Collapsable>

        {property?.floorplan_image && (
          <Collapsable title={'Floor Plan'} className={'p-3'}>
            <img src={property.floorplan_image} alt="Floor Plan" />
          </Collapsable>
        )}

        <Collapsable title={'EPC'} className={'p-3'} tldrInfo={<></>}>
          <div className={'flex flex-col gap-3'}>
            <p className={'text-sm uppercase text-beenition-gray'}>
              {EPC_DETAILS.lastUpdated}
            </p>
            <p className={'text-sm font-semibold uppercase'}>Current EPC</p>
            <img src={property.epc_rating_image} alt="EPC Rating" />
            {/*<List>*/}
            {/*  {EPC_DETAILS.recommendations.map((recommendation, index) => (*/}
            {/*    <ListItem key={index} className={'flex justify-between'}>*/}
            {/*      <p>{recommendation.name}</p>*/}
            {/*      <p>{recommendation.cost}</p>*/}
            {/*    </ListItem>*/}
            {/*  ))}*/}
            {/*</List>*/}
          </div>
        </Collapsable>

        <Collapsable
          title={'Nearby Places within 30 min walk'}
          className={'p-3'}
          tldrInfo={
            <div
              className={'flex w-full flex-row flex-wrap justify-between px-20'}
            >
              {nearby_places.map((place, index) => (
                <ScoreDisplay key={index} score={place} />
              ))}
            </div>
          }
        >
          <div className={'flex flex-col gap-3'}>
            <MapWithMarker
              house_lat={property.house.location.latitude}
              house_long={property.house.location.longitude}
              pois={
                pointOfInterest?.map((poi) => ({
                  name: poi.name,
                  lat: poi.location.latitude,
                  lng: poi.location.longitude,
                  type: MapType.COFFEE_SHOP,
                })) || []
              }
              show_walking_circles
            />
          </div>
        </Collapsable>

        <Collapsable
          title={'Schools'}
          className={'p-3'}
          tldrInfo={
            <div className={'flex w-full flex-row justify-between px-20'}>
              {schoolLoading ? (
                <p>Loading...</p>
              ) : (
                SCHOOLS_SCORES.map((school, index) => (
                  <ScoreDisplay key={index} score={school} />
                ))
              )}
            </div>
          }
        >
          {schoolLoading ? (
            <p>Loading...</p>
          ) : (
            <div className={'flex flex-row gap-3'}>
              <div className={'w-full flex-1 gap-3'}>
                <p className={'text-sm font-semibold uppercase'}>Schools</p>
                <NativeSelect
                  variant={'outlined'}
                  className={'mt-3 w-full'}
                  onChange={(e) => setSelectedSchool(e.target.value)}
                >
                  {SCHOOLS_OPTIONS.map((option, index) => (
                    <option key={index} value={option.value}>
                      {option.label}
                    </option>
                  ))}
                </NativeSelect>
                <div className={'mt-3'}>
                  <div className={'flex flex-row justify-between'}>
                    <p className={'text-sm font-semibold uppercase'}>
                      Offsted Rating
                    </p>
                    <p className={'text-sm font-semibold uppercase'}>
                      {schoolDetails?.ofstedRating}
                    </p>
                  </div>
                  <div className={'flex flex-row justify-between'}>
                    <p className={'text-sm font-semibold uppercase'}>
                      Offsted Inspection Date
                    </p>
                    <p className={'text-sm font-semibold uppercase'}>
                      {schoolDetails?.inspectionDate}
                    </p>
                  </div>
                  <div className={'flex flex-row justify-between'}>
                    <p className={'text-sm font-semibold uppercase'}>
                      Capacity
                    </p>
                    <p className={'text-sm font-semibold uppercase'}>
                      {schoolDetails?.capacity}
                    </p>
                  </div>
                  <div className={'flex flex-row justify-between'}>
                    <p className={'text-sm font-semibold uppercase'}>
                      Religion
                    </p>
                    <p className={'text-sm font-semibold uppercase'}>
                      {schoolDetails?.religion}
                    </p>
                  </div>
                  <div className={'flex flex-row justify-between'}>
                    <p className={'text-sm font-semibold uppercase'}>
                      Caters to Special Needs
                    </p>
                    <p className={'text-sm font-semibold uppercase'}>
                      {schoolDetails?.specialNeeds}
                    </p>
                  </div>
                  <Button
                    variant={'contained'}
                    onClick={() => {
                      const getReport = async () => {
                        console.log(selectedSchool);
                        if (!selectedSchool) {
                          return;
                        }
                        const report =
                          await getOffstedRatingPdfSchoolV1SchoolGetOffstedRatingPost(
                            {
                              client: client,
                              body: {
                                school_id: selectedSchool,
                              },
                            },
                          );
                        if (report.data?.url) {
                          window.open(report.data?.url);
                        } else {
                          alert('No report found for this school');
                        }
                      };
                      getReport().catch(console.error);
                    }}
                  >
                    Download Ofsted Report
                  </Button>
                </div>
                <PieChart
                  series={[
                    {
                      data: [
                        { label: 'Boys', value: schoolDetails?.numberOfBoys },
                        { label: 'Girls', value: schoolDetails?.numberOfGirls },
                      ],
                    },
                  ]}
                  className={'mt-5 w-full'}
                  height={200}
                />
              </div>
              <div className={'w-full flex-[2]'}>
                <MapWithMarker
                  house_lat={property.house.location.latitude}
                  house_long={property.house.location.longitude}
                  pois={
                    schools?.map((school) => ({
                      name: school.school.name,
                      lat: school.latitude,
                      lng: school.longitude,
                      type: MapType.SCHOOL,
                    })) || []
                  }
                  show_walking_circles
                />
              </div>
            </div>
          )}
        </Collapsable>

        <Collapsable
          title={'Broadband Deals'}
          tldrInfo={
            <div
              className={
                'flex w-full flex-row items-center justify-between gap-3'
              }
            >
              <img
                src={
                  'https://prod.ctassets.virginmedia.com/uploads/VM_Logo_White_optimised_large_8314779544.png'
                }
                className={'h-8 flex-1 bg-red-600 object-contain p-1'}
                alt={'Broadband'}
              />
              <div className={'w-full flex-[5]'}>
                <div
                  className={
                    'flex h-8 w-[100%] items-center bg-beenition-dark_blue p-3'
                  }
                >
                  <p
                    className={
                      'text-sm font-semibold uppercase text-beenition-white'
                    }
                  >
                    330mbps
                  </p>
                </div>
              </div>
            </div>
          }
        >
          <div className={'flex flex-col gap-3'}>
            {BROADBAND_DEALS.map((deal, index) => (
              <div
                key={index}
                className={
                  'flex w-full flex-row items-center justify-between gap-3'
                }
              >
                <img
                  src={
                    'https://prod.ctassets.virginmedia.com/uploads/VM_Logo_White_optimised_large_8314779544.png'
                  }
                  className={'h-8 flex-1 bg-red-600 object-contain p-1'}
                  alt={'Broadband'}
                />
                <div className={'w-full flex-[5]'}>
                  <div
                    className={
                      'flex h-8 w-[100%] items-center bg-beenition-dark_blue p-3'
                    }
                  >
                    <p
                      className={
                        'text-sm font-semibold uppercase text-beenition-white'
                      }
                    >
                      {deal.speed}
                    </p>
                  </div>
                </div>
                <p
                  className={
                    'flex-1 text-right text-sm font-semibold uppercase text-beenition-gray'
                  }
                >
                  {deal.price}
                </p>
              </div>
            ))}
          </div>
        </Collapsable>

        <Collapsable
          title={'Historic Prices'}
          tldrInfo={
            <div className={'flex w-full flex-row justify-end px-20'}>
              <ScoreDisplay
                score={{
                  name: 'Price',
                  value: HISTORIC_PRICES.price,
                  icon: <ShowChart className={'text-beenition-dark_blue'} />,
                  postfix: HISTORIC_PRICES.year,
                }}
              />
            </div>
          }
        >
          <PropertyHistoryTimeline />
        </Collapsable>

        <Collapsable
          title={'Crime Rates within 30 min walk'}
          className={'p-3'}
          tldrInfo={
            crimesLoading ? (
              <p>Loading...</p>
            ) : (
              <div className={'flex w-full flex-row justify-end px-20'}>
                <ScoreDisplay
                  score={{
                    name: 'Local Crimes',
                    postfix: 'Past 1 year',
                    value: crimes?.length || 0,
                    icon: (
                      <GavelOutlined className={'text-beenition-dark_blue'} />
                    ),
                  }}
                />
              </div>
            )
          }
        >
          {crimesLoading ? (
            <p>Loading...</p>
          ) : (
            <div className={'flex flex-row gap-3'}>
              <div className={'w-full flex-1 gap-3'}>
                <p className={'text-sm font-semibold uppercase'}>Crime Rates</p>
                <NativeSelect
                  variant={'outlined'}
                  className={'mt-3 w-full'}
                  onChange={(e) => setCrimeTime(parseInt(e.target.value))}
                >
                  {crime_options.map((option, index) => (
                    <option key={index} value={option.value}>
                      {option.label}
                    </option>
                  ))}
                </NativeSelect>
                <div className={'mt-3'}>
                  {/* Additional crime rate details can be added here */}
                </div>
                <PieChart
                  series={[{ data: CRIME_RATES }]}
                  className={'mt-5 w-full'}
                  height={200}
                />
              </div>
              <div className={'w-full flex-[2]'}>
                <MapWithMarker
                  house_lat={property.house.location.latitude}
                  house_long={property.house.location.longitude}
                  show_walking_circles
                  pois={
                    selectedCrime?.map((crime) => ({
                      name: crime.crime_type,
                      lat: crime.location.latitude,
                      lng: crime.location.longitude,
                      type: MapType.CRIME,
                    })) || []
                  }
                />
              </div>
            </div>
          )}
        </Collapsable>
      </Container>
    </LocalizationProvider>
  );
};

export default PropertyPage;
