from src.service.usecase_runner.dep import get_uprn_building_fetcher

if __name__ == "__main__":
    for _ in get_uprn_building_fetcher().get_buildings():
        pass
