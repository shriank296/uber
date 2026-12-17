from uuid import UUID, uuid4

from fastapi.testclient import TestClient

from uber.models.driver import Driver
from uber.models.enums import DriverStatus


def test_driver_create(test_client: TestClient) -> None:
    data = {
        "first_name": "foo",
        "last_name": "bar",
        "status": "available",
        "latitude": 78.3,
        "longitude": -29.3,
    }
    response = test_client.post("/drivers", json=data)

    assert response.status_code == 201, response.json()
    response_data = response.json()
    assert response_data["firstName"] == "foo"
    assert response_data["lastName"] == "bar"
    assert response_data["status"] == "available"
    assert "id" in response_data


async def test_get_driver_with_id(
    test_client: TestClient, create_driver: Driver
) -> None:
    driver = await create_driver()
    response = test_client.get(f"/drivers/{driver.id}")
    assert response.status_code == 200
    response_data = response.json()
    assert UUID(response_data["id"]) == driver.id
    assert response_data["firstName"] == driver.first_name
    assert response_data["lastName"] == driver.last_name
    assert response_data["status"] == driver.status
    assert response_data["latitude"] == driver.latitude
    assert response_data["longitude"] == driver.longitude


def test_get_driver_raises_driver_not_found(
    test_client: TestClient,
) -> None:
    response = test_client.get(f"/drivers/{uuid4()}")
    response_data = response.json()
    assert response.status_code == 404
    assert response_data["error"]["code"] == "DRIVER_NOT_FOUND"
    assert response_data["error"]["message"] == "Driver not found"


async def test_available_driver(
    create_driver,
    test_client: TestClient,
) -> None:
    driver1 = await create_driver(status=DriverStatus.AVAILABLE)
    _ = await create_driver(status=DriverStatus.ON_TRIP)
    response = test_client.get("/drivers/available")
    response_data = next(
        driver for driver in response.json() if UUID(driver["id"]) == driver1.id
    )
    assert UUID(response_data["id"]) == driver1.id
    assert response_data["firstName"] == driver1.first_name
    assert response_data["lastName"] == driver1.last_name
    assert response_data["status"] == driver1.status
    assert response_data["latitude"] == driver1.latitude
    assert response_data["longitude"] == driver1.longitude


async def test_driver_update(
    create_driver,
    test_client: TestClient,
) -> None:
    driver1 = await create_driver(status=DriverStatus.AVAILABLE)
    response = test_client.patch(
        f"drivers/{driver1.id}/status", params={"status": "on_trip"}
    )
    response_data = response.json()
    assert UUID(response_data["id"]) == driver1.id
    assert response_data["firstName"] == driver1.first_name
    assert response_data["lastName"] == driver1.last_name
    assert response_data["status"] == DriverStatus.ON_TRIP
    assert response_data["latitude"] == driver1.latitude
    assert response_data["longitude"] == driver1.longitude


async def test_driver_update_return_empty_list(
    test_client: TestClient,
) -> None:
    response = test_client.patch(
        f"drivers/{uuid4()}/status", params={"status": "on_trip"}
    )
    response_data = response.json()
    assert response_data["error"]["code"] == "DRIVER_NOT_FOUND"
    assert response_data["error"]["message"] == "Driver not found"
