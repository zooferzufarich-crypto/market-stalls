export interface ParkingAPI {
  version: string;
}

declare global {
  interface Window {
    parkingAPI: ParkingAPI;
  }
}

export {};
