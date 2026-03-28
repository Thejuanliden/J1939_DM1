import can
import j1939


def on_message_received(priority, pgn, source, data):
    # PGN 65226 är DM1 (Diagnostic Message 1)
    if pgn == 65226:
        print(f"DM1 mottaget från nod: {source}")

        # DM1 innehåller DTCs (Diagnostic Trouble Codes)
        # De första två byten innehåller lampstatus
        lamp_status = data[0]
        flash_status = data[1]

        # Resterande data (4 bytes per styck) är själva felkoderna
        # En enkel DM1 kan innehålla flera DTCs
        dtc_data = data[2:]

        for i in range(0, len(dtc_data), 4):
            if len(dtc_data[i : i + 4]) < 4:
                break

            # Extrahera SPN (Suspect Parameter Number) och FMI (Failure Mode Identifier)
            # J1939 paketerar dessa bitvis, så lite bit-shifting krävs
            spn = (
                dtc_data[i] | (dtc_data[i + 1] << 8) | ((dtc_data[i + 2] & 0xE0) << 11)
            )
            fmi = dtc_data[i + 2] & 0x1F
            oc = dtc_data[i + 3] & 0x7F  # Occurrence Count

            if spn > 0:
                print(f"  -> Felkod: SPN {spn}, FMI {fmi}, Antal: {oc}")


def main():
    # Skapa en CAN-buss (anpassa 'interface' och 'channel' efter din hårdvara)
    # Exempel för SocketCAN på Linux:
    bus = can.interface.Bus(channel="can0", bustype="socketcan")

    # Skapa en J1939-controller
    ecu = j1939.ElectronicControlUnit()
    ecu.connect(bus)

    # Registrera en callback för att läsa meddelanden
    ecu.subscribe(on_message_received)

    print("Lyssnar efter J1939 DM1-meddelanden... Tryck Ctrl+C för att avsluta.")
    try:
        while True:
            pass
    except KeyboardInterrupt:
        ecu.disconnect()


if __name__ == "__main__":
    main()

