(function () {
    const dictionaries = {
        rw: {
            'BusTrack Rwanda': 'BusTrack Rwanda', 'Real-Time Bus Tracking': 'Gukurikirana bisi mu gihe nyacyo',
            'Kigali journey planner': 'Igenamigambi ry’urugendo i Kigali',
            'Explore': 'Ibyo wareba', 'Data & attribution': 'Amakuru n’uyatanze',
            'Footer navigation': 'Amahitamo yo hasi', 'Recorded bus stop': 'Aho bisi handitswe',
            'Selected location': 'Aho wahisemo', 'Bus with GPS': 'Bisi ifite GPS',
            'Home | BusTrack Rwanda': 'Ahabanza | BusTrack Rwanda',
            'Live Tracking | BusTrack Rwanda': 'Gukurikirana bisi | BusTrack Rwanda',
            'Kigali Routes & Stops | BusTrack Rwanda': 'Imihanda n’ahagarara i Kigali | BusTrack Rwanda',
            'Kigali Bus Stops | BusTrack Rwanda': 'Ahagarara bisi i Kigali | BusTrack Rwanda',
            'Plan a Journey | BusTrack Rwanda': 'Tegura urugendo | BusTrack Rwanda',
            'About BusTrack Rwanda': 'Ibyerekeye BusTrack Rwanda',
            'Shuffle background': 'Hindura ishusho y’inyuma',
            'Center on Kigali': 'Erekeza ikarita i Kigali',
            'Swap start and destination': 'Hinduranya aho uhera n’aho ujya',
            'Starting point and destination must be different locations.': 'Aho uhera n’aho ujya bigomba kuba ahantu hatandukanye.',
            'Choose both a starting point and a destination before swapping them.': 'Hitamo aho uhera n’aho ujya mbere yo kubihinduranya.',
            'Starting point and destination swapped.': 'Aho uhera n’aho ujya byahinduranyijwe.',
            'Location found. No recorded bus stop is currently available nearby.': 'Aho uri habonetse, ariko nta hantu hahagarara bisi handitswe hafi.',
            'Location found. Nearest recorded stop: {stop} ({distance} m). Your exact location is used for this search.': 'Aho uri habonetse. Aho bisi handitswe hafi ni {stop} ({distance} m). Aho uri nyakuri ni ho hakoreshwa mu gushakisha.',
            'Location permission was denied. Search for an area or choose a station instead.': 'Ntiwemereye gukoresha aho uri. Shakisha agace cyangwa uhitemo sitasiyo.',
            'Your location is unavailable. Search for an area or choose a station instead.': 'Aho uri ntihabonetse. Shakisha agace cyangwa uhitemo sitasiyo.',
            'Location request timed out. Try again or choose a station.': 'Igihe cyo gushaka aho uri cyarenze. Ongera ugerageze cyangwa uhitemo sitasiyo.',
            'Your location could not be determined. Search for an area instead.': 'Aho uri ntihamenyekanye. Shakisha agace aho gukoresha aho uri.',
            'Kigali weather: {temperature}°C, {condition}; precipitation {precipitation} mm. {advice} Source: Open-Meteo.': 'Ikirere cya Kigali: {temperature}°C, {condition}; imvura {precipitation} mm. {advice} Amakuru: Open-Meteo.',
            'Rain may affect travel; allow extra time.': 'Imvura ishobora gutinza urugendo; teganya igihe cy’inyongera.',
            'Check local conditions before travelling.': 'Banza urebe uko ikirere kimeze mbere yo kugenda.',
            'Weather data is temporarily unavailable. Please check local conditions.': 'Amakuru y’ikirere ntabonetse ubu. Banza urebe uko ikirere kimeze.',
            'Weather information is unavailable. Check local conditions before travelling.': 'Amakuru y’ikirere ntabonetse. Banza urebe uko ikirere kimeze mbere yo kugenda.',
            'clear': 'ikirere kirasukuye', 'mostly clear': 'ikirere ahanini kirasukuye',
            'partly cloudy': 'ibicu bimwe na bimwe', 'overcast': 'ibicu byinshi',
            'foggy': 'igihu', 'light drizzle': 'imvura y’urujejenje', 'drizzle': 'imvura y’urujejenje',
            'heavy drizzle': 'imvura y’urujejenje nyinshi', 'light rain': 'imvura nke', 'rain': 'imvura',
            'heavy rain': 'imvura nyinshi', 'rain showers': 'imvura y’akanya gato',
            'heavy rain showers': 'imvura nyinshi y’akanya gato', 'thunderstorms': 'inkuba n’imvura',
            'variable conditions': 'ikirere gihindagurika',
            'Road preview only — this is not a published bus route or timetable.': 'Iyi ni inzira y’ibarura gusa; si umuhanda wa bisi cyangwa ingengabihe byatangajwe.',
            'Road preview only; not a published bus route.': 'Iyi ni inzira y’ibarura gusa; si umuhanda wa bisi watangajwe.',
            '{notice} Approx. {distance} km, {duration} min by road. Source: {source}.':             '{notice} Hafi ya km {distance}, iminota {duration} mu muhanda. Amakuru: {source}.',
            'OpenStreetMap road network via OSRM': 'Imihanda ya OpenStreetMap ikoresheje OSRM',
            'straight-line estimate': 'ibarura ry’umurongo ugororotse',
            'Map tiles are temporarily unavailable. Stop and route records may still be shown.': 'Amakuru y’ikarita ntabonetse ubu. Amakuru y’ahagarara n’imihanda aracyagaragara.',
            'Home': 'Ahabanza', 'Live Tracking': 'Gukurikirana bisi', 'Routes & Stops': 'Imihanda n’ahagarara',
            'About': 'Ibyerekeye', 'Dashboard': 'Imbonerahamwe', 'Buses': 'Bisi', 'Drivers': 'Abatwara bisi',
            'Routes': 'Imihanda', 'Stops': 'Ahagarara', 'Reports': 'Raporo', 'My Buses': 'Bisi zanjye',
            'My Drivers': 'Abatwara bisi banjye', 'Trips': 'Ingendo', 'Driver Dashboard': 'Imbonerahamwe y’umushoferi',
            'My Dashboard': 'Imbonerahamwe yanjye', 'Bus Stops': 'Ahagarara bisi', 'Plan Journey': 'Tegura urugendo',
            'Logout': 'Sohoka', 'Sign In': 'Injira', 'Smart public transport': 'Ubwikorezi rusange bw’ubwenge',
            'Know where your bus is.': 'Menya aho bisi yawe iri.', 'Know when it arrives.': 'Menya igihe ihagerera.',
            'Plan your journey with clear bus locations, route information and estimated arrival updates across Kigali.': 'Tegura urugendo rwawe umenye aho bisi ziri, imihanda n’igihe ziteganyijwe kugerera i Kigali.',
            'Track a Bus': 'Kurikirana bisi', 'Plan Journey': 'Tegura urugendo',
            'Travel with more confidence': 'Genda wizeye kurushaho', 'Live bus locations': 'Aho bisi ziri ubu',
            'Arrival estimates': 'Igihe ziteganyijwe kugerera', 'Routes and stops': 'Imihanda n’ahagarara',
            'Where are you going?': 'Urashaka kujya he?', 'Starting area or bus stop': 'Aho uhera cyangwa aho bisi zihagarara',
            'Search': 'Shakisha', 'Or choose a recorded bus station': 'Cyangwa hitamo sitasiyo ya bisi iri muri sisitemu',
            'Choose a bus station': 'Hitamo sitasiyo ya bisi', 'Use my current location': 'Koresha aho ndi ubu',
            'Choose an area, station, or current location.': 'Hitamo agace, sitasiyo cyangwa aho uri ubu.',
            'Destination in Kigali': 'Aho ujya i Kigali', 'Search any Kigali area or destination': 'Shakisha agace ako ari ko kose i Kigali',
            'Click the map to set': 'Kanda ku ikarita ugaragaze', 'Destination': 'Aho ujya',
            'Starting point': 'Aho uhera', 'Find buses and routes': 'Shaka bisi n’imihanda',
            'Browse stops': 'Reba aho bisi zihagarara', 'Kigali map': 'Ikarita ya Kigali',
            'Create your passenger account': 'Fungura konti y’umugenzi', 'Plan trips, follow buses, and request seats.': 'Tegura ingendo, kurikirana bisi kandi usabe imyanya.',
            'Create my account': 'Fungura konti yanjye', 'Already have an account?': 'Usanzwe ufite konti?',
            'Sign in': 'Injira', 'Welcome Back': 'Murakaza neza', 'Login to your BusTrack Rwanda account': 'Injira muri konti yawe ya BusTrack Rwanda',
            'Forgot your password?': 'Wibagiwe ijambo ry’ibanga?', 'Register': 'Iyandikishe',
            'About BusTrack Rwanda': 'Ibyerekeye BusTrack Rwanda', 'Our story': 'Amateka yacu',
            'Our vision': 'Icyerekezo cyacu', 'Our mission': 'Intego yacu', 'How to use the site': 'Uko wakoresha uru rubuga',
            'Driver Dashboard': 'Imbonerahamwe y’umushoferi', 'Passenger boarding requests': 'Ubusabe bw’abagenzi bwo kwinjira',
            'Scheduled trips': 'Ingendo ziteganyijwe', 'Request seats': 'Saba imyanya', 'Approve places': 'Emeza imyanya',
            'No route matches these places in the current transit data.': 'Nta muhanda uhuza aha hantu uri muri sisitemu ubu.',
            'Search a Kigali neighborhood, landmark, street, or bus stop, use your location, or click the map.': 'Shakisha agace, ahantu hazwi, umuhanda cyangwa aho bisi zihagarara i Kigali; koresha aho uri cyangwa ukande ku ikarita.',
            'Place search is provided by OpenStreetMap. A searched place is not automatically a bus stop; route results need operator-published routes and stops.': 'Ishakisha ry’ahantu rikoresha OpenStreetMap. Ahantu washakishije si ngombwa ko ari ahahagarara bisi; bisaba ko umuyobozi w’ubwikorezi ashyiraho imihanda n’ahagarara byemejwe.',
            'Walking distances are approximate. Bus arrivals require current driver GPS; scheduled trip times and passenger places depend on operator and driver updates.': 'Intera yo kugenda n’amaguru ni igereranya. Igihe bisi ihagerera gisaba GPS nshya y’umushoferi; ingendo n’imyanya bigenwa n’amakuru mashya.',
            'Your route options will appear here.': 'Amahitamo y’urugendo rwawe azagaragara hano.',
            'No published bus route is currently recorded near both searched places. Ask an operator to add verified stops and route data; live arrivals require a scheduled or active trip with GPS.': 'Nta muhanda wa bisi wanditswe uhuza aha hantu. Saba umuyobozi kongeramo ahagarara n’imihanda byemejwe; kugera kwa bisi bisaba urugendo rufite GPS.',
            'Choose a starting area, select a station, or share your location.': 'Hitamo agace utangiriraho, sitasiyo cyangwa ukoreshe aho uri.',
            'Search for a starting area, choose a station, or share your location.': 'Shakisha aho uhera, hitamo sitasiyo cyangwa ukoreshe aho uri.',
            'Search for a destination or choose a recorded station.': 'Shakisha aho ujya cyangwa hitamo sitasiyo iri muri sisitemu.',
            'Create my account': 'Fungura konti yanjye', 'Choose your own username and password.': 'Hitamo izina ukoresha n’ijambo ry’ibanga ryawe.',
            'There is no shared default login; never use another passenger’s credentials.': 'Nta konti rusange ikoreshwa na bose; ntukoreshe amakuru y’undi mugenzi.',
            'Built for your journey': 'Byagenewe urugendo rwawe', 'Travel with more confidence': 'Genda wizeye kurushaho',
            'BusTrack Rwanda brings essential public transport information into one simple experience.': 'BusTrack Rwanda ikusanyiriza hamwe amakuru y’ingenzi y’ubwikorezi rusange mu buryo bworoshye.',
            'Open live map': 'Fungura ikarita y’aho bisi ziri', 'Check arrivals': 'Reba igihe bisi zigerera',
            'Explore routes': 'Shakisha imihanda', 'Start with your location': 'Tangirira aho uri',
            'Find a bus route toward your destination': 'Shaka umuhanda wa bisi ukuganisha aho ujya',
            'Share your location, choose a stop, and see matching routes and any available live bus estimates.': 'Sangiza aho uri, hitamo aho uhagarara, urebe imihanda ihuye n’igihe bisi ziteganyijwe kugerera.',
            'Plan my journey': 'Tegura urugendo rwanjye', 'About BusTrack Rwanda': 'Ibyerekeye BusTrack Rwanda',
            'Better transport information for every commuter': 'Amakuru meza y’urugendo kuri buri mugenzi',
            'BusTrack Rwanda connects commuters with transport operators and drivers through timely, accessible journey information.': 'BusTrack Rwanda ihuza abagenzi n’abakora ubwikorezi n’abashoferi ibaha amakuru y’ingendo ku gihe kandi yoroshye kubona.',
            'How it works': 'Uko bikora', 'Create account': 'Fungura konti', 'Open my dashboard': 'Fungura imbonerahamwe yanjye',
            'Simple, reliable public transport information for every journey.': 'Amakuru yoroshye kandi yizewe y’ubwikorezi rusange kuri buri rugendo.',
            'Driver Information': 'Amakuru y’umushoferi', 'Current Assignment': 'Umurimo uriho',
            'Share authorized GPS location': 'Sangiza GPS yemewe', 'Use My GPS': 'Koresha GPS yanjye',
            'Save Location': 'Bika aho ndi', 'End Trip': 'Soza urugendo', 'Start': 'Tangira',
            'My Saved Bus Stops': 'Aho bisi zihagarara nabitse', 'You have not saved any bus stops yet.': 'Nta hantu hahagarara bisi urabitse.',
            'Interface language': 'Ururimi', 'Toggle navigation': 'Fungura amahitamo', 'Switch to dark mode': 'Hindura ujye mu mwijima',
            'Switch to light mode': 'Hindura ujye ku rumuri', 'e.g. Nyabugogo, Remera, or a street': 'urugero: Nyabugogo, Remera cyangwa umuhanda',
            'No active buses are sharing current GPS.': 'Nta bisi iri kohereza GPS yayo ubu.',
            'Sign in with the username and password you chose when registering.': 'Injira ukoresheje izina n’ijambo ry’ibanga wahisemo wiyandikisha.',
            'Username': 'Izina ukoresha', 'Password': 'Ijambo ry’ibanga', 'First name': 'Izina',
            'Last name': 'Irindi zina', 'Email address': 'Imeyili', 'Phone number': 'Nimero ya telefoni',
            'Don’t have an account?': 'Nta konti ufite?', 'Don\'t have an account?': 'Nta konti ufite?'
        },
        fr: {
            'BusTrack Rwanda': 'BusTrack Rwanda', 'Real-Time Bus Tracking': 'Suivi des bus en temps réel',
            'Kigali journey planner': 'Planificateur de trajet à Kigali',
            'Explore': 'Explorer', 'Data & attribution': 'Données et attribution',
            'Footer navigation': 'Navigation de pied de page', 'Recorded bus stop': 'Arrêt de bus enregistré',
            'Selected location': 'Lieu sélectionné', 'Bus with GPS': 'Bus avec GPS',
            'Home | BusTrack Rwanda': 'Accueil | BusTrack Rwanda',
            'Live Tracking | BusTrack Rwanda': 'Suivi en direct | BusTrack Rwanda',
            'Kigali Routes & Stops | BusTrack Rwanda': 'Lignes et arrêts de Kigali | BusTrack Rwanda',
            'Kigali Bus Stops | BusTrack Rwanda': 'Arrêts de bus de Kigali | BusTrack Rwanda',
            'Plan a Journey | BusTrack Rwanda': 'Planifier un trajet | BusTrack Rwanda',
            'Shuffle background': 'Changer l’arrière-plan',
            'Center on Kigali': 'Centrer sur Kigali',
            'Swap start and destination': 'Inverser le départ et la destination',
            'Starting point and destination must be different locations.': 'Le départ et la destination doivent être différents.',
            'Choose both a starting point and a destination before swapping them.': 'Choisissez un départ et une destination avant de les inverser.',
            'Starting point and destination swapped.': 'Le départ et la destination ont été inversés.',
            'Location found. No recorded bus stop is currently available nearby.': 'Position trouvée, mais aucun arrêt enregistré à proximité.',
            'Location found. Nearest recorded stop: {stop} ({distance} m). Your exact location is used for this search.': 'Position trouvée. Arrêt enregistré le plus proche : {stop} ({distance} m). Votre position exacte est utilisée pour cette recherche.',
            'Location permission was denied. Search for an area or choose a station instead.': 'Accès à la position refusé. Recherchez un quartier ou choisissez une station.',
            'Your location is unavailable. Search for an area or choose a station instead.': 'Position indisponible. Recherchez un quartier ou choisissez une station.',
            'Location request timed out. Try again or choose a station.': 'Délai de localisation dépassé. Réessayez ou choisissez une station.',
            'Your location could not be determined. Search for an area instead.': 'Votre position n’a pas pu être déterminée. Recherchez plutôt un quartier.',
            'Kigali weather: {temperature}°C, {condition}; precipitation {precipitation} mm. {advice} Source: Open-Meteo.': 'Météo à Kigali : {temperature}°C, {condition} ; précipitations {precipitation} mm. {advice} Source : Open-Meteo.',
            'Rain may affect travel; allow extra time.': 'La pluie peut ralentir le trajet ; prévoyez plus de temps.',
            'Check local conditions before travelling.': 'Vérifiez les conditions locales avant de partir.',
            'Weather data is temporarily unavailable. Please check local conditions.': 'La météo est temporairement indisponible. Vérifiez les conditions locales.',
            'Weather information is unavailable. Check local conditions before travelling.': 'La météo est indisponible. Vérifiez les conditions locales avant de partir.',
            'clear': 'dégagé', 'mostly clear': 'plutôt dégagé', 'partly cloudy': 'partiellement nuageux',
            'overcast': 'couvert', 'foggy': 'brumeux', 'light drizzle': 'bruine légère',
            'drizzle': 'bruine', 'heavy drizzle': 'bruine forte', 'light rain': 'pluie légère',
            'rain': 'pluie', 'heavy rain': 'forte pluie', 'rain showers': 'averses',
            'heavy rain showers': 'fortes averses', 'thunderstorms': 'orages',
            'variable conditions': 'conditions variables',
            'Road preview only — this is not a published bus route or timetable.': 'Aperçu routier uniquement — ce n’est ni une ligne de bus publiée ni un horaire.',
            'Road preview only; not a published bus route.': 'Aperçu routier uniquement ; ce n’est pas une ligne de bus publiée.',
            '{notice} Approx. {distance} km, {duration} min by road. Source: {source}.': '{notice} Environ {distance} km, {duration} min par la route. Source : {source}.',
            'OpenStreetMap road network via OSRM': 'Réseau routier OpenStreetMap via OSRM',
            'straight-line estimate': 'estimation en ligne droite',
            'Map tiles are temporarily unavailable. Stop and route records may still be shown.': 'Les tuiles de la carte sont indisponibles. Les arrêts et lignes enregistrés restent consultables.',
            'Home': 'Accueil', 'Live Tracking': 'Suivi en direct', 'Routes & Stops': 'Lignes et arrêts',
            'About': 'À propos', 'Dashboard': 'Tableau de bord', 'Buses': 'Bus', 'Drivers': 'Conducteurs',
            'Routes': 'Lignes', 'Stops': 'Arrêts', 'Reports': 'Rapports', 'My Buses': 'Mes bus',
            'My Drivers': 'Mes conducteurs', 'Trips': 'Trajets', 'Driver Dashboard': 'Tableau de bord conducteur',
            'My Dashboard': 'Mon tableau de bord', 'Bus Stops': 'Arrêts de bus', 'Plan Journey': 'Planifier un trajet',
            'Logout': 'Déconnexion', 'Sign In': 'Se connecter', 'Smart public transport': 'Transport public intelligent',
            'Know where your bus is.': 'Sachez où se trouve votre bus.', 'Know when it arrives.': 'Sachez quand il arrive.',
            'Plan your journey with clear bus locations, route information and estimated arrival updates across Kigali.': 'Planifiez votre trajet avec les positions des bus, les lignes et les heures d’arrivée estimées à Kigali.',
            'Track a Bus': 'Suivre un bus', 'Plan Journey': 'Planifier un trajet',
            'Travel with more confidence': 'Voyagez en toute confiance', 'Live bus locations': 'Position des bus en direct',
            'Arrival estimates': 'Heures d’arrivée estimées', 'Routes and stops': 'Lignes et arrêts',
            'Where are you going?': 'Où allez-vous ?', 'Starting area or bus stop': 'Départ : quartier ou arrêt de bus',
            'Search': 'Rechercher', 'Or choose a recorded bus station': 'Ou choisissez une station enregistrée',
            'Choose a bus station': 'Choisir une station', 'Use my current location': 'Utiliser ma position actuelle',
            'Choose an area, station, or current location.': 'Choisissez un quartier, une station ou votre position actuelle.',
            'Destination in Kigali': 'Destination à Kigali', 'Search any Kigali area or destination': 'Rechercher un quartier ou une destination à Kigali',
            'Click the map to set': 'Cliquez sur la carte pour définir', 'Destination': 'Destination',
            'Starting point': 'Point de départ', 'Find buses and routes': 'Trouver des bus et des lignes',
            'Browse stops': 'Voir les arrêts', 'Kigali map': 'Carte de Kigali',
            'Create your passenger account': 'Créer votre compte passager', 'Plan trips, follow buses, and request seats.': 'Planifiez vos trajets, suivez les bus et demandez des places.',
            'Create my account': 'Créer mon compte', 'Already have an account?': 'Vous avez déjà un compte ?',
            'Sign in': 'Se connecter', 'Welcome Back': 'Bon retour', 'Login to your BusTrack Rwanda account': 'Connectez-vous à votre compte BusTrack Rwanda',
            'Forgot your password?': 'Mot de passe oublié ?', 'Register': 'S’inscrire',
            'About BusTrack Rwanda': 'À propos de BusTrack Rwanda', 'Our story': 'Notre histoire',
            'Our vision': 'Notre vision', 'Our mission': 'Notre mission', 'How to use the site': 'Comment utiliser le site',
            'Passenger boarding requests': 'Demandes de places des passagers', 'Scheduled trips': 'Trajets programmés',
            'Request seats': 'Demander des places', 'Approve places': 'Confirmer les places',
            'No route matches these places in the current transit data.': 'Aucune ligne enregistrée ne relie ces lieux pour le moment.',
            'Search a Kigali neighborhood, landmark, street, or bus stop, use your location, or click the map.': 'Recherchez un quartier, un lieu, une rue ou un arrêt à Kigali, utilisez votre position ou cliquez sur la carte.',
            'Place search is provided by OpenStreetMap. A searched place is not automatically a bus stop; route results need operator-published routes and stops.': 'La recherche de lieux utilise OpenStreetMap. Un lieu trouvé n’est pas automatiquement un arrêt ; les lignes nécessitent des arrêts vérifiés et publiés par un opérateur.',
            'Walking distances are approximate. Bus arrivals require current driver GPS; scheduled trip times and passenger places depend on operator and driver updates.': 'Les distances à pied sont approximatives. Les arrivées nécessitent le GPS récent du conducteur ; horaires et places dépendent des mises à jour des opérateurs et conducteurs.',
            'Your route options will appear here.': 'Vos options de trajet apparaîtront ici.',
            'No published bus route is currently recorded near both searched places. Ask an operator to add verified stops and route data; live arrivals require a scheduled or active trip with GPS.': 'Aucune ligne enregistrée ne relie ces lieux. Demandez à un opérateur d’ajouter des arrêts vérifiés ; les arrivées en direct nécessitent un trajet et un GPS.',
            'Choose a starting area, select a station, or share your location.': 'Recherchez un départ, choisissez une station ou partagez votre position.',
            'Search for a starting area, choose a station, or share your location.': 'Recherchez un départ, choisissez une station ou partagez votre position.',
            'Search for a destination or choose a recorded station.': 'Recherchez une destination ou choisissez une station enregistrée.',
            'Choose your own username and password.': 'Choisissez votre propre nom d’utilisateur et mot de passe.',
            'There is no shared default login; never use another passenger’s credentials.': 'Il n’existe pas de compte partagé ; n’utilisez jamais les identifiants d’un autre passager.',
            'Built for your journey': 'Pensé pour votre trajet', 'Travel with more confidence': 'Voyagez en toute confiance',
            'BusTrack Rwanda brings essential public transport information into one simple experience.': 'BusTrack Rwanda rassemble les informations essentielles sur les transports publics dans un service simple.',
            'Open live map': 'Ouvrir la carte en direct', 'Check arrivals': 'Voir les arrivées',
            'Explore routes': 'Explorer les lignes', 'Start with your location': 'Commencez par votre position',
            'Find a bus route toward your destination': 'Trouver un bus vers votre destination',
            'Share your location, choose a stop, and see matching routes and any available live bus estimates.': 'Partagez votre position, choisissez un arrêt et consultez les lignes correspondantes et les arrivées disponibles.',
            'Plan my journey': 'Planifier mon trajet', 'Better transport information for every commuter': 'De meilleures informations de transport pour tous',
            'BusTrack Rwanda connects commuters with transport operators and drivers through timely, accessible journey information.': 'BusTrack Rwanda relie les passagers, les opérateurs et les conducteurs grâce à des informations de trajet accessibles et à jour.',
            'How it works': 'Comment ça marche', 'Create account': 'Créer un compte', 'Open my dashboard': 'Ouvrir mon tableau de bord',
            'Simple, reliable public transport information for every journey.': 'Des informations simples et fiables sur les transports publics pour chaque trajet.',
            'Driver Information': 'Informations du conducteur', 'Current Assignment': 'Affectation actuelle',
            'Share authorized GPS location': 'Partager la position GPS autorisée', 'Use My GPS': 'Utiliser mon GPS',
            'Save Location': 'Enregistrer la position', 'End Trip': 'Terminer le trajet', 'Start': 'Démarrer',
            'My Saved Bus Stops': 'Mes arrêts de bus enregistrés', 'You have not saved any bus stops yet.': 'Vous n’avez pas encore enregistré d’arrêt de bus.',
            'Interface language': 'Langue', 'Toggle navigation': 'Ouvrir le menu', 'Switch to dark mode': 'Activer le mode sombre',
            'Switch to light mode': 'Activer le mode clair', 'e.g. Nyabugogo, Remera, or a street': 'ex. Nyabugogo, Remera ou une rue',
            'No active buses are sharing current GPS.': 'Aucun bus ne partage actuellement sa position GPS.',
            'Sign in with the username and password you chose when registering.': 'Connectez-vous avec le nom d’utilisateur et le mot de passe choisis lors de votre inscription.',
            'Username': 'Nom d’utilisateur', 'Password': 'Mot de passe', 'First name': 'Prénom',
            'Last name': 'Nom', 'Email address': 'Adresse e-mail', 'Phone number': 'Téléphone',
            'Don’t have an account?': 'Vous n’avez pas de compte ?', 'Don\'t have an account?': 'Vous n’avez pas de compte ?'
        },
        sw: {
            'BusTrack Rwanda': 'BusTrack Rwanda', 'Real-Time Bus Tracking': 'Ufuatiliaji wa mabasi kwa wakati halisi',
            'Kigali journey planner': 'Mpangilio wa safari Kigali',
            'Explore': 'Gundua', 'Data & attribution': 'Data na marejeo',
            'Footer navigation': 'Urambazaji wa chini', 'Recorded bus stop': 'Kituo cha basi kilichorekodiwa',
            'Selected location': 'Mahali palipochaguliwa', 'Bus with GPS': 'Basi lenye GPS',
            'Home | BusTrack Rwanda': 'Mwanzo | BusTrack Rwanda',
            'Live Tracking | BusTrack Rwanda': 'Ufuatiliaji wa moja kwa moja | BusTrack Rwanda',
            'Kigali Routes & Stops | BusTrack Rwanda': 'Njia na vituo vya Kigali | BusTrack Rwanda',
            'Kigali Bus Stops | BusTrack Rwanda': 'Vituo vya mabasi vya Kigali | BusTrack Rwanda',
            'Plan a Journey | BusTrack Rwanda': 'Panga safari | BusTrack Rwanda',
            'Shuffle background': 'Badilisha mandhari ya nyuma',
            'Center on Kigali': 'Weka ramani katikati ya Kigali',
            'Swap start and destination': 'Badilisha mwanzo na unakoenda',
            'Starting point and destination must be different locations.': 'Mwanzo na unakoenda lazima ziwe sehemu tofauti.',
            'Choose both a starting point and a destination before swapping them.': 'Chagua mwanzo na unakoenda kabla ya kuvibadilisha.',
            'Starting point and destination swapped.': 'Mwanzo na unakoenda vimebadilishwa.',
            'Location found. No recorded bus stop is currently available nearby.': 'Mahali umepatikana, lakini hakuna kituo cha basi kilichorekodiwa karibu.',
            'Location found. Nearest recorded stop: {stop} ({distance} m). Your exact location is used for this search.': 'Mahali umepatikana. Kituo kilichorekodiwa kilicho karibu ni {stop} ({distance} m). Mahali ulipo hasa panatumika kwa utafutaji huu.',
            'Location permission was denied. Search for an area or choose a station instead.': 'Ruhusa ya mahali imekataliwa. Tafuta eneo au chagua kituo.',
            'Your location is unavailable. Search for an area or choose a station instead.': 'Mahali ulipo hapapatikani. Tafuta eneo au chagua kituo.',
            'Location request timed out. Try again or choose a station.': 'Muda wa kupata mahali umeisha. Jaribu tena au chagua kituo.',
            'Your location could not be determined. Search for an area instead.': 'Mahali ulipo hapakuweza kupatikana. Tafuta eneo badala yake.',
            'Kigali weather: {temperature}°C, {condition}; precipitation {precipitation} mm. {advice} Source: Open-Meteo.': 'Hali ya hewa Kigali: {temperature}°C, {condition}; mvua {precipitation} mm. {advice} Chanzo: Open-Meteo.',
            'Rain may affect travel; allow extra time.': 'Mvua inaweza kuchelewesha safari; panga muda zaidi.',
            'Check local conditions before travelling.': 'Angalia hali ya eneo kabla ya kusafiri.',
            'Weather data is temporarily unavailable. Please check local conditions.': 'Taarifa za hali ya hewa hazipatikani kwa sasa. Angalia hali ya eneo.',
            'Weather information is unavailable. Check local conditions before travelling.': 'Taarifa za hali ya hewa hazipatikani. Angalia hali ya eneo kabla ya kusafiri.',
            'clear': 'anga safi', 'mostly clear': 'anga safi kwa kiasi kikubwa',
            'partly cloudy': 'mawingu kiasi', 'overcast': 'mawingu mengi', 'foggy': 'ukungu',
            'light drizzle': 'manyunyu mepesi', 'drizzle': 'manyunyu', 'heavy drizzle': 'manyunyu mengi',
            'light rain': 'mvua nyepesi', 'rain': 'mvua', 'heavy rain': 'mvua kubwa',
            'rain showers': 'manyunyu ya ghafla', 'heavy rain showers': 'manyunyu makubwa',
            'thunderstorms': 'mvua ya radi', 'variable conditions': 'hali ya hewa inayobadilika',
            'Road preview only — this is not a published bus route or timetable.': 'Onyesho la barabara pekee — si njia au ratiba ya basi iliyochapishwa.',
            'Road preview only; not a published bus route.': 'Onyesho la barabara pekee; si njia ya basi iliyochapishwa.',
            '{notice} Approx. {distance} km, {duration} min by road. Source: {source}.': '{notice} Takriban km {distance}, dakika {duration kwa barabara. Chanzo: {source}.',
            'OpenStreetMap road network via OSRM': 'Mtandao wa barabara wa OpenStreetMap kupitia OSRM',
            'straight-line estimate': 'makadirio ya mstari wa moja kwa moja',
            'Map tiles are temporarily unavailable. Stop and route records may still be shown.': 'Ramani haipatikani kwa sasa. Taarifa za vituo na njia bado zinaweza kuonekana.',
            'Home': 'Mwanzo', 'Live Tracking': 'Ufuatiliaji wa moja kwa moja', 'Routes & Stops': 'Njia na vituo',
            'About': 'Kuhusu', 'Dashboard': 'Dashibodi', 'Buses': 'Mabasi', 'Drivers': 'Madereva',
            'Routes': 'Njia', 'Stops': 'Vituo', 'Reports': 'Ripoti', 'My Buses': 'Mabasi yangu',
            'My Drivers': 'Madereva wangu', 'Trips': 'Safari', 'Driver Dashboard': 'Dashibodi ya dereva',
            'My Dashboard': 'Dashibodi yangu', 'Bus Stops': 'Vituo vya mabasi', 'Plan Journey': 'Panga safari',
            'Logout': 'Toka', 'Sign In': 'Ingia', 'Smart public transport': 'Usafiri wa umma wa kisasa',
            'Know where your bus is.': 'Jua basi lako lilipo.', 'Know when it arrives.': 'Jua litakapowasili.',
            'Plan your journey with clear bus locations, route information and estimated arrival updates across Kigali.': 'Panga safari yako kwa kuona mabasi, njia na makadirio ya muda wa kuwasili Kigali.',
            'Track a Bus': 'Fuatilia basi', 'Plan Journey': 'Panga safari',
            'Travel with more confidence': 'Safiri kwa uhakika zaidi', 'Live bus locations': 'Mahali mabasi yalipo sasa',
            'Arrival estimates': 'Makadirio ya kuwasili', 'Routes and stops': 'Njia na vituo',
            'Where are you going?': 'Unaelekea wapi?', 'Starting area or bus stop': 'Eneo la kuanzia au kituo cha basi',
            'Search': 'Tafuta', 'Or choose a recorded bus station': 'Au chagua kituo kilichorekodiwa',
            'Choose a bus station': 'Chagua kituo cha basi', 'Use my current location': 'Tumia mahali nilipo sasa',
            'Choose an area, station, or current location.': 'Chagua eneo, kituo, au mahali ulipo sasa.',
            'Destination in Kigali': 'Unakoenda Kigali', 'Search any Kigali area or destination': 'Tafuta eneo au unakoenda popote Kigali',
            'Click the map to set': 'Bofya ramani kuweka', 'Destination': 'Unakoenda',
            'Starting point': 'Mahali pa kuanzia', 'Find buses and routes': 'Tafuta mabasi na njia',
            'Browse stops': 'Angalia vituo', 'Kigali map': 'Ramani ya Kigali',
            'Create your passenger account': 'Fungua akaunti ya abiria', 'Plan trips, follow buses, and request seats.': 'Panga safari, fuatilia mabasi na uombe nafasi.',
            'Create my account': 'Fungua akaunti yangu', 'Already have an account?': 'Tayari una akaunti?',
            'Sign in': 'Ingia', 'Welcome Back': 'Karibu tena', 'Login to your BusTrack Rwanda account': 'Ingia kwenye akaunti yako ya BusTrack Rwanda',
            'Forgot your password?': 'Umesahau nenosiri?', 'Register': 'Jisajili',
            'About BusTrack Rwanda': 'Kuhusu BusTrack Rwanda', 'Our story': 'Historia yetu',
            'Our vision': 'Dira yetu', 'Our mission': 'Dhamira yetu', 'How to use the site': 'Jinsi ya kutumia tovuti',
            'Passenger boarding requests': 'Maombi ya abiria kupanda', 'Scheduled trips': 'Safari zilizopangwa',
            'Request seats': 'Omba nafasi', 'Approve places': 'Thibitisha nafasi',
            'No route matches these places in the current transit data.': 'Hakuna njia iliyorekodiwa inayounganisha maeneo haya kwa sasa.',
            'Search a Kigali neighborhood, landmark, street, or bus stop, use your location, or click the map.': 'Tafuta mtaa, alama maarufu, barabara au kituo cha basi Kigali; tumia mahali ulipo au bofya ramani.',
            'Place search is provided by OpenStreetMap. A searched place is not automatically a bus stop; route results need operator-published routes and stops.': 'Utafutaji wa maeneo hutumia OpenStreetMap. Eneo lililotafutwa si lazima liwe kituo cha basi; njia zinahitaji vituo vilivyothibitishwa na mwendeshaji.',
            'Walking distances are approximate. Bus arrivals require current driver GPS; scheduled trip times and passenger places depend on operator and driver updates.': 'Umbali wa kutembea ni makadirio. Muda wa basi unahitaji GPS ya dereva ya sasa; ratiba na nafasi hutegemea taarifa mpya za waendeshaji na madereva.',
            'Your route options will appear here.': 'Chaguo za safari yako zitaonekana hapa.',
            'No published bus route is currently recorded near both searched places. Ask an operator to add verified stops and route data; live arrivals require a scheduled or active trip with GPS.': 'Hakuna njia ya basi iliyorekodiwa inayounganisha maeneo haya. Mwombe mwendeshaji aongeze vituo vilivyothibitishwa; muda wa sasa unahitaji safari na GPS.',
            'Choose a starting area, select a station, or share your location.': 'Tafuta mahali pa kuanzia, chagua kituo au tumia mahali ulipo.',
            'Search for a starting area, choose a station, or share your location.': 'Tafuta mahali pa kuanzia, chagua kituo au tumia mahali ulipo.',
            'Search for a destination or choose a recorded station.': 'Tafuta unakoenda au chagua kituo kilichorekodiwa.',
            'Choose your own username and password.': 'Chagua jina la mtumiaji na nenosiri lako mwenyewe.',
            'There is no shared default login; never use another passenger’s credentials.': 'Hakuna akaunti ya pamoja; usitumie kamwe taarifa za kuingia za abiria mwingine.',
            'Built for your journey': 'Imeundwa kwa safari yako', 'Travel with more confidence': 'Safiri kwa uhakika zaidi',
            'BusTrack Rwanda brings essential public transport information into one simple experience.': 'BusTrack Rwanda huweka pamoja taarifa muhimu za usafiri wa umma katika huduma rahisi.',
            'Open live map': 'Fungua ramani ya moja kwa moja', 'Check arrivals': 'Angalia muda wa kuwasili',
            'Explore routes': 'Angalia njia', 'Start with your location': 'Anza na mahali ulipo',
            'Find a bus route toward your destination': 'Tafuta njia ya basi kuelekea unakoenda',
            'Share your location, choose a stop, and see matching routes and any available live bus estimates.': 'Shiriki mahali ulipo, chagua kituo, uone njia zinazofaa na makadirio ya mabasi yanayopatikana.',
            'Plan my journey': 'Panga safari yangu', 'Better transport information for every commuter': 'Taarifa bora za usafiri kwa kila abiria',
            'BusTrack Rwanda connects commuters with transport operators and drivers through timely, accessible journey information.': 'BusTrack Rwanda huunganisha abiria, waendeshaji na madereva kupitia taarifa za safari zinazopatikana kwa wakati.',
            'How it works': 'Jinsi inavyofanya kazi', 'Create account': 'Fungua akaunti', 'Open my dashboard': 'Fungua dashibodi yangu',
            'Simple, reliable public transport information for every journey.': 'Taarifa rahisi na za kuaminika za usafiri wa umma kwa kila safari.',
            'Driver Information': 'Taarifa za dereva', 'Current Assignment': 'Kazi ya sasa',
            'Share authorized GPS location': 'Shiriki mahali pa GPS palipoidhinishwa', 'Use My GPS': 'Tumia GPS yangu',
            'Save Location': 'Hifadhi mahali', 'End Trip': 'Maliza safari', 'Start': 'Anza',
            'My Saved Bus Stops': 'Vituo vyangu vya basi vilivyohifadhiwa', 'You have not saved any bus stops yet.': 'Bado hujahifadhi kituo chochote cha basi.',
            'Interface language': 'Lugha', 'Toggle navigation': 'Fungua menyu', 'Switch to dark mode': 'Washa hali ya giza',
            'Switch to light mode': 'Washa hali ya mwanga', 'e.g. Nyabugogo, Remera, or a street': 'mf. Nyabugogo, Remera au barabara',
            'No active buses are sharing current GPS.': 'Hakuna basi linaloshiriki GPS yake kwa sasa.',
            'Sign in with the username and password you chose when registering.': 'Ingia kwa kutumia jina la mtumiaji na nenosiri ulilochagua ulipojisajili.',
            'Username': 'Jina la mtumiaji', 'Password': 'Nenosiri', 'First name': 'Jina la kwanza',
            'Last name': 'Jina la ukoo', 'Email address': 'Anwani ya barua pepe', 'Phone number': 'Nambari ya simu',
            'Don’t have an account?': 'Huna akaunti?', 'Don\'t have an account?': 'Huna akaunti?'
        }
    };

    const textState = new WeakMap();
    const attributeState = new WeakMap();
    const languageSelect = document.getElementById('language-select');
    let currentLanguage = 'en';
    const originalDocumentTitle = document.title;

    function t(key, params) {
        const dictionary = dictionaries[currentLanguage] || {};
        let translated = dictionary[key];
        if (translated === undefined) {
            translated = key;
            if (
                currentLanguage !== 'en'
                && (
                    window.location.hostname === 'localhost'
                    || window.location.hostname === '127.0.0.1'
                )
            ) {
                console.warn(`Missing ${currentLanguage} translation: ${key}`);
            }
        }
        Object.keys(params || {}).forEach(parameter => {
            translated = translated.split(`{${parameter}}`).join(String(params[parameter]));
        });
        return translated;
    }

    function translateNode(node) {
        const previous = textState.get(node);
        const current = node.nodeValue;
        const original = previous && current === previous.translated ? previous.original : current;
        const trimmed = original.trim();
        const leading = original.slice(0, original.length - original.trimStart().length);
        const trailing = original.slice(original.trimEnd().length);
        const translated = (dictionaries[currentLanguage] || {})[trimmed] || trimmed;
        const output = `${leading}${translated}${trailing}`;
        textState.set(node, {original, translated: output});
        if (current !== output) node.nodeValue = output;
    }

    function translateAttribute(element, attribute) {
        const value = element.getAttribute(attribute);
        if (value === null) return;
        let states = attributeState.get(element);
        if (!states) {
            states = new Map();
            attributeState.set(element, states);
        }
        const previous = states.get(attribute);
        const original = previous && value === previous.translated ? previous.original : value;
        const translated = (dictionaries[currentLanguage] || {})[original.trim()] || original;
        states.set(attribute, {original, translated});
        if (value !== translated) element.setAttribute(attribute, translated);
    }

    function translateSubtree(root) {
        const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
        let node;
        while ((node = walker.nextNode())) translateNode(node);
        if (root.nodeType === Node.ELEMENT_NODE) {
            ['placeholder', 'aria-label', 'title'].forEach(attribute => translateAttribute(root, attribute));
            root.querySelectorAll('[placeholder], [aria-label], [title]').forEach(element => {
                ['placeholder', 'aria-label', 'title'].forEach(attribute => translateAttribute(element, attribute));
            });
        }
    }

    function translateMarkedText() {
        document.querySelectorAll('[data-bustrack-i18n-key]').forEach(element => {
            const key = element.dataset.bustrackI18nKey;
            const params = JSON.parse(element.dataset.bustrackI18nParams || '{}');
            element.textContent = t(key, params);
        });
    }

    function setTranslatedText(element, key, params) {
        element.dataset.bustrackI18nKey = key;
        element.dataset.bustrackI18nParams = JSON.stringify(params || {});
        element.textContent = t(key, params);
    }

    function setLanguage(language) {
        currentLanguage = dictionaries[language] ? language : 'en';
        document.documentElement.lang = currentLanguage === 'rw' ? 'rw' : currentLanguage;
        translateSubtree(document.body);
        translateMarkedText();
        const dictionary = dictionaries[currentLanguage] || {};
        document.title = dictionary[originalDocumentTitle] || originalDocumentTitle
            .split(' | ')
            .map(part => dictionary[part] || part)
            .join(' | ');
        if (languageSelect) languageSelect.value = currentLanguage;
        try {
            localStorage.setItem('bustrack-language', currentLanguage);
        } catch (error) {
            console.warn('Language preference could not be saved:', error);
        }
        document.dispatchEvent(new CustomEvent('busTrackLanguageChanged', {
            detail: {language: currentLanguage}
        }));
    }

    window.t = t;
    window.busTrackTranslate = t;
    window.BusTrackI18n = {t, setLanguage, setText: setTranslatedText};

    if (languageSelect) {
        languageSelect.addEventListener('change', () => setLanguage(languageSelect.value));
    }
    let savedLanguage = 'en';
    try {
        savedLanguage = localStorage.getItem('bustrack-language') || 'en';
    } catch (error) {
        console.warn('Language preference storage is unavailable:', error);
    }
    setLanguage(savedLanguage);

    const observer = new MutationObserver(mutations => {
        mutations.forEach(mutation => {
            if (mutation.type === 'characterData') translateNode(mutation.target);
            mutation.addedNodes.forEach(node => {
                if (node.nodeType === Node.TEXT_NODE) translateNode(node);
                else if (node.nodeType === Node.ELEMENT_NODE) translateSubtree(node);
            });
        });
    });
    observer.observe(document.body, {subtree: true, childList: true, characterData: true});
})();
