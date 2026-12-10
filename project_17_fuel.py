class Vehicle(ABC):
    """Абстрактный базовый класс транспортного средства."""

    def _init_(self, name: str, tank_capacity: float, initial_fuel: float = 0.0) -> None:
        if tank_capacity <= 0:
            raise ValueError("Объём бака должен быть больше 0")
        self.name = name
        self.tank_capacity = float(tank_capacity)
        self._fuel = 0.0
        self.fuel = initial_fuel

    @property
    def fuel(self) -> float:
        """Текущий уровень топлива в баке (в литрах)."""
        return self._fuel

    @fuel.setter
    def fuel(self, value: float) -> None:
        if value < 0:
            self._fuel = 0.0
        elif value > self.tank_capacity:
            self._fuel = self.tank_capacity
        else:
            self._fuel = float(value)

    @abstractmethod
    def fuel_needed(self, km: float) -> float:
        """Возвращает количество топлива (в литрах), необходимое на дистанцию km."""
        pass

    def refuel(self, liters: float) -> float:
        """Заправляет бак и возвращает фактически залитое количество литров."""
        if liters <= 0:
            return 0.0
        before = self._fuel
        self.fuel = self._fuel + liters
        return round(self._fuel - before, 4)

    def can_drive(self, km: float) -> bool:
        """Проверяет, хватит ли текущего топлива в баке на поездку km."""
        if km < 0:
            raise ValueError("Дистанция не может быть отрицательной")
        return self._fuel >= self.fuel_needed(km)

    def drive(self, km: float) -> bool:
        """Совершает поездку на km км, если хватает топлива. Возвращает True/False."""
        if km < 0:
            raise ValueError("Дистанция не может быть отрицательной")
        needed = self.fuel_needed(km)
        if self._fuel < needed:
            return False
        self._fuel -= needed
        return True

    def _repr_(self) -> str:
        return (
            f"{self._class.name_}(name={self.name!r}, "
            f"fuel={self._fuel:.2f}/{self.tank_capacity:.2f} л)"
        )


class Sedan(Vehicle):
    """Седан: 8 л на 100 км."""

    def _init_(self, name: str, tank_capacity: float = 50.0, initial_fuel: float = 0.0) -> None:
        super()._init_(name, tank_capacity, initial_fuel)

    def fuel_needed(self, km: float) -> float:
        if km < 0:
            raise ValueError("Дистанция не может быть отрицательной")
        return (km / 100.0) * 8.0


class Truck(Vehicle):
    """Грузовик: 20 л на 100 км + 2 л на 100 км за каждую тонну груза."""

    def _init_(
        self,
        name: str,
        cargo_tons: float = 0.0,
        tank_capacity: float = 150.0,
        initial_fuel: float = 0.0,
    ) -> None:
        if cargo_tons < 0:
            raise ValueError("Масса груза не может быть отрицательной")
        self.cargo_tons = float(cargo_tons)
        super()._init_(name, tank_capacity, initial_fuel)

    def fuel_needed(self, km: float) -> float:
        if km < 0:
            raise ValueError("Дистанция не может быть отрицательной")
        rate_per_100km = 20.0 + 2.0 * self.cargo_tons
        return (km / 100.0) * rate_per_100km


class Hybrid(Vehicle):
    """Гибрид: первые 50 км без топлива, дальше 5 л на 100 км."""

    def _init_(self, name: str, tank_capacity: float = 45.0, initial_fuel: float = 0.0) -> None:
        super()._init_(name, tank_capacity, initial_fuel)

    def fuel_needed(self, km: float) -> float:
        if km < 0:
            raise ValueError("Дистанция не может быть отрицательной")
        electric_km = min(km, 50.0)
        gas_km = max(0.0, km - electric_km)
        return (gas_km / 100.0) * 5.0


class Fleet:
    """Автопарк для планирования поездок и оценки расхода."""

    def _init_(self, vehicles: list[Vehicle] | None = None) -> None:
        self.vehicles: list[Vehicle] = list(vehicles) if vehicles else []

    def add_vehicle(self, vehicle: Vehicle) -> None:
        self.vehicles.append(vehicle)

    def check_fuel_for_trip(self, km: float) -> dict[str, bool]:
        """Доп. функция 1: проверяет, хватит ли топлива каждой машине на поездку km."""
        return {v.name: v.can_drive(km) for v in self.vehicles}

    def rank_by_fuel_needed(self, km: float, reverse: bool = False) -> list[tuple[Vehicle, float]]:
        """Доп. функция 2: сортирует машины по расходу топлива на заданный путь km."""
        ranked = [(v, v.fuel_needed(km)) for v in self.vehicles]
        ranked.sort(key=lambda item: item[1], reverse=reverse)
        return ranked


if _name_ == "_main_":
    # Проверка контрольных примеров из задания:
    sedan_test = Sedan("Test Sedan")
    truck_test = Truck("Test Truck", cargo_tons=4)
    hybrid_test = Hybrid("Test Hybrid")

    assert round(sedan_test.fuel_needed(200), 2) == 16.0
    assert round(truck_test.fuel_needed(150), 2) == 42.0
    assert round(hybrid_test.fuel_needed(250), 2) == 10.0

    # Пример работы автопарка и закрытого поля _fuel:
    fleet = Fleet([
        Sedan("Camry", tank_capacity=60, initial_fuel=20),
        Truck("Kamaz", cargo_tons=4, tank_capacity=200, initial_fuel=30),
        Hybrid("Prius", tank_capacity=45, initial_fuel=12),
    ])

    trip_km = 250
    print(f"Поездка на {trip_km} км:")
    for vehicle, needed in fleet.rank_by_fuel_needed(trip_km):
        enough = vehicle.can_drive(trip_km)
        print(f"  - {vehicle.name}: нужно {needed:.1f} л | хватит топлива: {'да' if enough else 'нет'}")

    print("\nЗаправляем Kamaz на 500 л (бак 200 л):")
    added = fleet.vehicles[1].refuel(500)
    print(f"  Фактически залито: {added} л, в баке: {fleet.vehicles[1].fuel} л")

    print("\nПробуем проехать 250 км на Prius:")
    success = fleet.vehicles[2].drive(250)
    print(f"  Поездка выполнена: {success}, остаток в баке: {fleet.vehicles[2].fuel:.1f} л")