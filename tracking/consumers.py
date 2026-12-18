from channels.generic.websocket import AsyncJsonWebsocketConsumer


class TripTrackingConsumer(AsyncJsonWebsocketConsumer):
    group_name = 'kigali_bus_tracking'

    async def connect(self):
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()
        await self.send_json({
            'type': 'tracking.connected',
            'message': 'Waiting for authorized GPS updates.',
        })

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data=None, bytes_data=None):
        await self.send_json({
            'type': 'tracking.readonly',
            'message': 'Location updates must be posted through the authenticated driver endpoint.',
        })

    async def bus_location(self, event):
        await self.send_json(event['payload'])
