"""RTU frames with CRC transported over a transparent TCP socket."""
import asyncio

class DeviceClient:
    def __init__(self, host, port, slave):
        self.host = host
        self.port = int(port)
        self.slave = int(slave)
        self._client = None
        self._lock = asyncio.Lock()

    async def _connect(self):
        if self._client is None:
            from pymodbus import FramerType
            from pymodbus.client import AsyncModbusTcpClient
            self._client = AsyncModbusTcpClient(self.host, port=self.port, framer=FramerType.SOCKET, timeout=4, retries=1)
        if not self._client.connected:
            if not await self._client.connect():
                self.close()
                raise ConnectionError("Nie mozna polaczyc z konwerterem TCP/RS485")

    async def read(self, address, count=1):
        async with self._lock:
            await self._connect()
            try:
                result = await self._client.read_holding_registers(address, count=count, device_id=self.slave)
                if result.isError():
                    raise ConnectionError(str(result))
                return result.registers
            except Exception:
                self.close()
                raise

    async def write(self, address, value):
        async with self._lock:
            await self._connect()
            try:
                result = await self._client.write_register(address, value=value & 0xffff, device_id=self.slave)
                if result.isError():
                    raise ConnectionError(str(result))
            except Exception:
                self.close()
                raise

    def close(self):
        if self._client is not None:
            self._client.close()
            self._client = None
