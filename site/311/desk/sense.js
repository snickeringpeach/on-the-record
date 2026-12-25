/* Providence 311 desk: the emergency check's second reading. Written by hand (x-desk-emerg-live, Dec 25 2026). Loaded after emergency.js, and wrapped round it.
   emergency.js knows wordings. This knows meanings: a person + lying or not waking + a road; people feeling sick + a furnace; water + anything electrical.
   It reads English and Spanish together, puts a misspelled or sounded-out word right ("caye", "watter", "kemando") and then looks for the pair.
   It can only ADD: the answer is the stronger of the two readings, so nothing emergency.js holds is let go. If it fails, emergency.js's answer stands.
   In the page, no network, no AI model. It over-fires on purpose: a false alarm costs one tap. And it still misses things: that is why the page asks first, and keeps 911 over the form. */
(function (root) {
  "use strict";
  var BASE = root.DeskEmergency || (typeof module !== "undefined" && module.exports && typeof require === "function" ? require("./311-desk-emergency.js") : null);
  if (!BASE || BASE.sense) return;
  var VERSION = "sense 1 (2026-12-25)";

  // ---- the words, by what they mean. No accents: emergency.js's normal() takes them off
  var V = {
    person: "person persons people man men woman women guy guys someone somebody lady ladies boy boys girl girls kid kids child children baby toddler infant teenager teen dad daddy father mom mommy mother grandma grandmother grandpa grandfather uncle aunt son daughter brother sister husband wife girlfriend boyfriend friend roommate neighbor neighbors tenant worker workers driver cyclist bicyclist pedestrian passenger student elderly gentleman he she him her hombre hombres mujer mujeres senor senora senorita persona personas alguien gente nino nina ninos ninas bebe bebes muchacho muchacha joven chico chica abuelo abuela abuelito abuelita viejito viejita anciano anciana mama papa madre padre hijo hija hijos hijas hermano hermana tio tia esposo esposa marido vecino vecina amigo amiga trabajador trabajadores obrero obreros chofer conductor ciclista peaton",
    smallkid: "child children baby babies toddler toddlers infant infants kid kids boy girl nino nina ninos ninas nene nena bebe bebes",
    elder: "elderly dementia alzheimer alzheimers grandmother grandfather grandma grandpa abuelo abuela abuelito abuelita anciano anciana viejito viejita demencia",
    lie: "lying laying slumped sprawled collapsed tirado tirada tirados tiradas acostado acostada recostado recostada tumbado tumbada",
    out: "unconscious unresponsive fainted inconsciente inconcientes desmayado desmayada desmayo desplomo",
    sleep: "sleep sleeping asleep dormido dormida durmiendo",
    road: "road street sidewalk highway crosswalk intersection ground floor snow ice tracks driveway stairs steps calle acera carretera autopista suelo piso nieve hielo vias escaleras banqueta",
    middle: "middle medio mitad",
    object: "trash garbage mattress mattresses tree trees branch branches limb sign signs couch furniture bag bags bin bins barrel barrels debris stuff things bike bikes scooter scooters glass leaves needles wood pole poles dog dogs cat raccoon animal deer skunk junk tires tire box boxes clothes cart carts asphalt pipe pipes brick bricks cement concrete gravel sod litter bottles cans food cone cones basura colchon arbol arboles rama ramas letrero muebles mueble bolsa bolsas perro perros gato animal escombros vidrio llantas ropa comida cosas",
    sick: "dizzy nauseous nausea nauseated headache headaches sick lightheaded vomiting vomit vomited puking faint fainting woozy drowsy mareado mareada mareados mareadas mareo mareos nauseas vomitando vomito vomitar vomitos",
    many: "we us our everyone everybody both family kids children all roommates tenants todos todas nosotros familia hijos ninos",
    heat: "furnace boiler heater heating heat generator stove oven fireplace chimney grill grilling barbecue bbq charcoal calefaccion calentador caldera estufa generador horno chimenea carbon",
    alarm: "alarm alarms detector detectors beeping beeps alarma alarmas pitando sonando sonar",
    monoxide: "monoxide monoxido",
    fall: "fell falls falling fallen tripped slipped cayo cayeron caido caida resbalo tropezo",
    height: "manhole hole well pozo alcantarilla roof ladder stairs window balcony scaffold scaffolding porch deck bridge tree techo escalera escaleras ventana balcon andamio puente arbol",
    hurtpart: "head leg legs arm arms neck back hip face skull ankle chest cabeza pierna piernas brazo brazos cuello espalda cadera cara tobillo pecho",
    hurt: "hurt injured broke broken bleeding blood pain sangre sangrando sangra herido herida herir dolor roto rota quebro rompio",
    blood: "blood bleeding bloody bleeds sangre sangrando sangra",
    water: "water flooded flooding flood floods wet leak leaking leaks soaked underwater submerged agua inundado inundada inundo inundacion mojado mojada gotera goteras goteando burst dripping pouring overflowed overflowing",
    electric: "outlet outlets socket sockets breaker breakers fuse fuses electrical electric electricity wiring cord cords wire wires panel enchufe enchufes tomacorriente tomacorrientes electricidad electrico electrica electricos electricas fusible fusibles cable cables lampara lamparas",
    wire: "wire wires cable cables cord cords",
    spark: "sparks sparking sparkling chispa chispas chispeando",
    downish: "down fell fall fallen falling hanging dangling lying laying buzzing sparking sparks snapped touching across ground cayo caido caidos cayeron colgando cuelga cuelgan tirado tirados suelto sueltos chispas chispa suelo",
    smell: "smell smells smelling smelled smelly odor stink stinks stench huele guele uele juele oler olor olores",
    gas: "gas gass gaz propane propano",
    building: "house home building apartment garage porch roof fence window windows kitchen basement attic room wall shed dumpster car truck van casa edificio apartamento garaje techo cerca ventana ventanas cocina sotano cuarto pared carro camion patio tienda",
    vehicle: "car cars truck trucks van vans suv bus vehicle taxi jeep pickup carro carros camion camioneta auto coche vehiculo guagua",
    river: "river canal lake pond bay ocean harbor sea cove reservoir rio lago laguna mar bahia estanque canal",
    struct: "building roof ceiling wall deck porch balcony stairs stairwell scaffold scaffolding chimney bridge floor garage crane house edificio techo pared balcon escalera escaleras andamio chimenea puente piso casa muro",
    gives: "collapsed collapsing collapse fell falling fall fallen caving caved crumbling sagging cracking buckling derrumbo derrumbando derrumbe cayo cayendo callo caen caer hundiendo colapso colapsando",
    alone: "alone lost wandering unattended unsupervised abandoned solo sola solos solas solito solita perdido perdida abandonado abandonada",
    crying: "crying screaming llorando gritando",
    dark: "dark cold night freezing hot oscuro oscuras frio noche calor"
  };
  // words of ordinary reports, and everyday words, a letter or two from a word above: left as typed
  var KEEP = "the a an and or of to in on at by is it its be was are has have had not no yes this that these those there their they them then than with without from for as so if but our out off over up near next new now here where when what who why how very too also just only one two three year years time day days week month about after again any area as been before being below best better bill block body book both bring broad called can cant car care case cases city clean clear close closed coat code come comes coming cost could count court cover curb cut dear deal dead deep did does done door doors drain drains drive each early east easy end ever every fast feel feet few field file fill find fine fix fixed flat follow foot form found four free front full get gets give go goes going good grass great green had hall hand handle hard hate head hear heard help high hill hit hold hole holes hope hot hour hours how huge ideal keep kept key land lane large last late later lead least leave left less let letter level life light lights like line lines list little live lives load local long look looks loose lot lots loud low made mail main make many mark may mean meet mess metal mile mind mine miss missing more most move moved much must name need needs never nice noise none north note number often old once open order other own page paid paint park parked parking part parts pass past pave paved pay people pick picked piece pile place plan plant play please plow point police pool poor post power price pull push put quick quiet rain ramp rat rats read real rear red rent repair report request rest right ring rock rocks run runs rust sad safe said salt same sand save say school seat see seem seen send sent set several sewer shade shape share sharp shop short should show shut side signal since sink sinkhole site sits size slow small smoke smoking snowed some soon sort south space speed spot stand start state stay step still stop stops store storm story stuck such sure take tall tell test thank thanks thin thing think third thought through throw tight today told took top total touch tow towed town toxic track traffic trail tried trim turn turned turning type under until upset use used using usually vacant valley visit wait walk walking walks want warm wash waste watch way weeds weight well went west wheel whole wide will wind wing winter wish word words work works world worse worst would wrong yard yellow yet you your young zone"
    + " boarding boiling bold bore born bottom bound brand brown brush build built bulb bump bumps burned burnt busy button cable calls came camp cap card careful cars catch caught cause center chain chair chance change charge cheap check church class climb clock clogged cloth coast coach cold collar collect collected colored company concern condition corner correct counter couple course crack cracked cracks crash crew crews crime crossing crowd dad damage damaged damp danger daily deck deal delay design desk detail die died dig dirt dirty dock dollar dozen draft drew drop dry due dump dumped dust duty edge eight else empty enter entire equal erosion event exact exit extra eye fact fail failed fair fairly faith family fan far farm fault fear fed fee fence fight finish first fish five floor flow flower fly fold folk food force forced forest forget forward frame fresh fridge fruit fuel fun gate gave glad glass goal gone grade grand grate gray grew ground group grow grown guard guess guide habit hair half handicap handy hang happen happy harm hasn hasnt haven hazard hazards health heavy height held hello hidden hire holder holding honest hood horn horse host hose hotel however human hung hurry idea idle idling illegal inch inside iron island issue item jam job join joint jump just kick kill kind kitchen knee knew know known lack lady lamp large latch laugh law lawn lay layer layers leaf lean leaning learn legal length lid lift limit lined lining link liquid liquor load loader lock logs lose loss love luck lunch mad major maker male map march market match matter maybe meal meant meat media medical melt member mention mild milk mill minor minute mistake mix model mold moment money mood moon motor mount mouse mouth mowed mowing mud music narrow nature neat neck net news nor nose notice nurse oak obvious ocean odd offer office oil okay ones onto opened outside oven overflow owner owners pace pack pair pan paper parent parents party patch patched path patient pavement paving peace pedal peel pen permit pet phone photo picture pieces pig pine pink pit pitch plain plane plastic plate plates plenty plug pocket pond popular port possible pothole potholes pound pour powder practice present press pretty prevent print private problem process proper protect proud public pump pure purple purse quality quarter quite race rack radio rail rails raise ran range rare rate rather reach ready reason receive recent record recycle recycling refuse regular remain remove removed repaired repave replace resident residents response restore result return review rid ride rider riding rights rise risk roads rolled roll root roots rope rough round route row rude ruin rule rules rush sale sample save scale scared scene score screen seal season second section seed self sell sense series serious serve service seven sewage shake shall sheet shelf shell shelter shine ship shirt shoe shoes shoot shore shoulder shovel shoveled shower shrub shrubs sided sidewalks sight silent silver simple sincerely sing single sir sister sit sitting six skate skin skip sky slab slam slide slight slip slope slowly smart smash snap soap social soft soil sold solid solve song soul sound source spare speak special speeding spend spill spoke spots spray spread spring square stack staff stage stain stair stake stalled standing star stated station steal steel steep stick sticker stinking stock stone stones stood storage stream strange strip strips strong structure student study stump style summer sun supply support surface swamp sweep sweeper sweeping sweet swim swing switch system table tag takes talk tank tap tape tar tax team tear tell tenant tenants term terrible thick third thirty thousand thrown tickets tie till tip tire tired tone tool tools topic torn touch tough tour toward tower toy trace trade train trap trash travel treat trench trick trip trips truly trunk trust truth try trying tube tunnel twice ugly unable unit unless unsafe upon urgent valid value van vast vehicle vehicles view village violation visible voice volume vote wage waist walkway wants warn warning washed wasn wasnt waves weak wear weather wedge weed weekly weird welcome wheel wheels whether white widen wider wild window winds wine wire wise within woke won wonder wood woods wore worn worry worth wound wrap write writing wrote yell yelling zoning"
    + " walled halls balls calls falls malls hills bills pills filled filling killed killing pulled pulling rolled rolling selling telling willing boxed fixing mixed relax faced placed paced raced traced braced spaced fades faded bones cones tones zones stones hones lines pines vines signed singing string bring ringing rings wings kings stoves gloves drivers rivers divers covers movers lovers loner loners floored flooring roofing rooms broom brooms booms looming blooming lamp lamps ramps camps stamps damped dumping pumping jumping bumping humps lumps slumped slump dumps jumps pumps bumps stumps trumps plumbing climbing numbing combing bombing coming homing timing liming rhyming"
    + " el la los las un una unos unas de del al en y o que se me te le lo les su sus mi mis tu no si es son esta estan estaba hay por para con sin como mas muy ya pero cuando donde desde hasta hace dias dia semana semanas mes meses ano anos ayer hoy ahora aqui ahi alli este esta esto ese esa eso otro otra otros todo toda cada quien porque favor gracias ciudad parque escuela iglesia tienda esquina frente lado atras arriba abajo hueco huecos bache baches poste postes luz luces foco semaforo nieve lluvia recoger recogido recogieron camino cera mucho mucha muchos muchas poco grande pequeno malo mala bueno necesito quiero puede pueden favor lote solar jardin parqueo parada bus carta cama cana caja cajas casas cosa cosas copa ropa sopa rama mesa misa pasa pasan paso peso piso pico pieza plaza placa playa pala palo pelo pena pozo pone poner puerta puertas ponen ruido ruidos musica perro ratas ratones rata sale salen saca sacar sala salio salida seco sigue siempre sobre tapa tapado tapada tarde tiene tienen tira tiran tiro toma tubo tubos tuberia vecinos vecino vez veces viene vienen vive viven vivo"
    + " abatement acres aging alder along angle arbor assert attracting aware bac bagel ban bans barely barred barrier barriers bases beaches bearing behaves betting bias bicycles bikers binds bites black blends books boot bootleg bot bravo breeding brett brewer brighter brink broker brook buoys buying cache cached call caller calling calved calves calving camera candle cane canyon capped cards carer cares cargo carol carr carried carries carry carrying cats cave caveat chars chart charts checking chile choosing clara clones closes cohorts collapses collared collars color commas comment conducted connector contents contested cores corps costs courts crashing crawling crest current dade detected detection detections device director directors diver donor donors draining drier driven drives dropping easing either electronic facing failing fails fairer fanned fant farther faster fasting fatter feces fills fir flatter floating flowing flows fod folded folding folds footer frames french fronting generate generated generation given gloss header heading healing hearing heart hiding hillside hiring hunter incurred injuries insider insight insured interaction intervention jetting keyless kinds knight lanes leader leading leads leans leases leasing leaving letting leveed levees levels lever levers levied lighter linear liner living lodes looking louder maine matches matters mature meter mooring nit older outlier packed padded paired pane parade parsed passed patching patents patients payments peaking pearls personal personally phase phases picking piles pip poaching pooled popes poses pushing putting python quotes reaction reactions responses richer rubber sailed saved saving saying scarring scars scatter scorer sealing seating seeding seeking segment sells senior seniority sensor setting settling seventh shipped shot showed shred sic sideways sinks skill skipped sleepy slipping sma smaller smas smashed snell somehow sonnet sooner spanning sparklike sparse speaking spell spelled spelling spellings spells sporting spreading stacked stacks staffing staging starred stars starting starts starve stating stayed staying stealing steeple steering stepping steve straddling straight strait stranding streak stress stretch sub swapped sweeps taped tapped teaching tech ten theres thinks thins thirds thomas tides tiers ties tiles times torching traces tracked tract tracts trails trained trains trans traps tries trimmed tripled tuning typed types unamended unde vane vanes varied varies vehicular vesting vic vine visiting voter votes voting wager wagering waited waiter waiting waiver walter watcher watering wetter wiles winning wipes wondering wooden worked writer written zipped"
    + " cuadra cuadras cubierta cuida corta corte cortar cerrado cerrar cerraron cierra calles aceras servicio senal senales tierra hierba hojas verde negro negra blanco nuevo nueva viejo vieja viejos tanto manera madera pintura pintar pintado parado parados estacionado estacionados estaciona barrio barrer barren limpia limpiar limpien arregla arreglar arreglen reparar reportar reporte queja pedir pido quiere quieren pase pasos puesto puestos lleva llevan llevar lleno llena llenas roedores rejas reja alcantarilla drenaje desague salud sucia sucio sucias tapas tanque taller varios varias mismo misma manana martes miercoles lunes jueves viernes sabado domingo enero febrero marzo abril mayo junio julio agosto cortaron corten llego llega llegan llaman llame llamar hablo sembrar podar poden cerveza contenedor contenedores pintada dano danado danada danados vecindario mayor mejor peor segundo primero tercero tercer numero avenida cruce peatonal velocidad rapido rapida ruidoso fiesta fiestas gritan ladra ladran ladrando quemado quemada quemados quemadas quemaron quemo tirando golpeado golpeada golpearon rompieron";      // keep.py

  // sounds alike, in either language: calle/caye, huele/uele, vecino/besino, watter/water, evry/every
  function sound(w) {
    w = w.replace(/^kn/, "n").replace(/^wr/, "r").replace(/ght/g, "t").replace(/ph/g, "f").replace(/wh/g, "w").replace(/sh/g, "S").replace(/ch/g, "C").replace(/qu(?=[ei])/g, "k").replace(/gu(?=[ei])/g, "g").replace(/g(?=[ei])/g, "j").replace(/c(?=[eiy])/g, "s").replace(/[ckq]/g, "k").replace(/z/g, "s").replace(/v/g, "b").replace(/ll/g, "y").replace(/x/g, "ks").replace(/h/g, "");
    w = w.replace(/(.)\1+/g, "$1").replace(/ea|ie|ei/g, "e").replace(/ou/g, "u").replace(/ai|ay|ey/g, "a").replace(/y/g, "i");
    return w.length > 3 && w[w.length - 1] === "e" ? w.slice(0, -1) : w;
  }
  function apart(a, b, most) {      // letters dropped, added, changed or swapped with the next
    if (Math.abs(a.length - b.length) > most) return most + 1;
    var two = [], one = [], now, i, j, x, low; for (j = 0; j <= b.length; j++) one.push(j);
    for (i = 1; i <= a.length; i++) {
      now = [i]; low = i;
      for (j = 1; j <= b.length; j++) {
        x = Math.min(one[j] + 1, now[j - 1] + 1, one[j - 1] + (a[i - 1] !== b[j - 1] ? 1 : 0));
        if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) x = Math.min(x, two[j - 2] + 1);
        now.push(x); if (x < low) low = x;
      }
      if (low > most) return most + 1;
      two = one; one = now;
    }
    return one[b.length];
  }
  var MEANS = new Map(), KNOWN = [], PLAIN = new Set(KEEP.split(" ")), SEEN = new Map(), BY = new Map();
  Object.keys(V).forEach(function (k) { V[k].split(" ").forEach(function (w) { if (!MEANS.has(w)) { MEANS.set(w, {}); } MEANS.get(w)[k] = 1; }); });
  // words the phrases below read, which no list above holds
  "moving move breathing breathe wake waking awake responding respond talk kick kicking getting broken breaking break into door doors window kill shoot stab threatening threatened hitting beating punching choking strangling attacking stabbing drowning drown sinking sank inside trapped underneath under screaming parents adult mother shock shocked zapped faucet carbon rotten eggs burning flames fire ceiling started since conscious lips labios blue purple azules morados respira respirar mueve mover despierta despertar responde reacciona levantar levanta contesta habla quemando incendiando ardiendo incendio fuego humo llamas atropello atropellaron atropellado atropellada ahogando ahogo ahogandose rompiendo tumbando forzando puerta matar matarme golpeando pegando encerrado encerrada cerradas ventanas atrapado atrapada atrapados hundio hundiendo flotando debajo encima corriente calambre padres encontramos encontrar aparece aparecen pistola cuchillo navaja machete disparos dispararon disparando auxilio socorro ayuda convulsiones convulsionando sobredosis infarto podrido podridos huevos prendieron prendimos prendi encendieron derrumbo cabeza knife pistol"
    .split(" ").forEach(function (w) { if (!MEANS.has(w)) MEANS.set(w, {}); });
  MEANS.forEach(function (_, w) { var s = sound(w); if (w.length > 3 || w === "gas") KNOWN.push([w, s]); if (!BY.has(s)) BY.set(s, w); });
  // short or texted words that no count of letters would reach
  var ALIAS = { ppl: "people", gurl: "girl", grl: "girl", gril: "girl", kidz: "kids", sum1: "someone", sm1: "someone", some1: "someone", wier: "wire", wyer: "wire", wiar: "wire", gass: "gas", gaz: "gas", fier: "fire", fyer: "fire", smok: "smoke", smoak: "smoke", blud: "blood", blod: "blood", hed: "head", hert: "hurt", dor: "door", dore: "door", kik: "kick", kikin: "kicking", stopt: "stopped", stoped: "stopped", bleu: "blue", bludy: "bloody", ninio: "nino", bebi: "bebe", monosido: "monoxido", aint: "not", rite: "right", wont: "won't", cant: "can't", dont: "don't", isnt: "isn't", doesnt: "doesn't", hes: "he's", shes: "she's", theres: "there's", im: "i'm" };
  function right(w) {      // the word it was meant for, or itself
    if (ALIAS[w]) return ALIAS[w];
    if (MEANS.has(w) || PLAIN.has(w) || w.length < 3 || w.length > 18 || /\d/.test(w)) return w;
    if (SEEN.has(w)) return SEEN.get(w);
    var s = sound(w), best = w, cost = 9, i, k, d, ds, n, c;
    if (s.length > 2 && BY.has(s)) best = BY.get(s);
    else for (i = 0; i < KNOWN.length; i++) {
      d = KNOWN[i][0]; ds = KNOWN[i][1]; n = Math.min(d.length, w.length); c = 9;
      if (n < 4 || Math.abs(d.length - w.length) > 2 || (w[0] !== d[0] && s[0] !== ds[0] && !(w[0] === d[1] && w[1] === d[0]))) continue;
      if (n === 4 && d.length === 4) { if (w.split("").sort().join() === d.split("").sort().join() && apart(w, d, 1) === 1) c = 2; }      // two letters swapped
      else { k = apart(w, d, n > 7 ? 2 : 1); if (k <= (n > 7 ? 2 : 1)) c = 2 * k; }
      if (Math.min(s.length, ds.length) >= 5) { k = apart(s, ds, 1); if (k <= 1) c = Math.min(c, 2 * k + 1); }
      if (c < cost) { cost = c; best = d; }
    }
    if (SEEN.size > 600) SEEN.clear();
    SEEN.set(w, best); return best;
  }

  // ordinary names that hold a danger word, taken out first
  var MASK = [
    /\b(?:water|canal|river|pond|lake|ocean|bay|harbor|harbour|fountain|bridge|park|garden|tree|sea|cove|lakeview|house|gas|power|smoke|wall|roof|deck|porch|ladder|chestnut) (?:st|street|ave|avenue|rd|road|dr|drive|blvd|boulevard|pl|place|way|ln|court|terrace|parkway)\b/g,
    /\b(?:gas|gasoline) (?:station|stations|staton|company|bill|bills|price|prices|pump|pumps|powered|mains? work|work|tax|cap|money)\b/g, /\bestacion de (?:gas|gasolina)\b/g, /\bgasolinera\b/g, /\b(?:for|get|buy|out of|on) gas\b(?= (?:and|at|every|in the morning|here|there)\b)/g, /\bcompan?ia de(?:l)? (?:gas|luz)\b/g,
    /\bfire (?:hydrants?|hidrants?|hydrent|stations?|lanes?|departments?|dept|pits?|trucks?|engines?|escapes?|house|drills?|sprinklers?|extinguishers?|zones?|works|place|chief|code|marshal|box|boxes|safety|ants?|sale)\b/g, /\b(?:contra|estacion de|hidrante de|boca de) incendios?\b/g, /\bfuegos artificiales\b/g, /\balarmas? (?:de|contra) (?:incendios?|fuego)\b/g, /\b(?:street|traffic|stop|side|bike|head|tail|parking lot) ?lights?\b/g, /\blight ?(?:poles?|posts?)\b/g,
    /\bbod(?:y|ies) (?:shop|shops|work|of water)\b/g, /\b(?:heating|heat|heater) (?:bill|bills|assistance|season|lamp|oil|company|wave|island|islands|help)\b/g, /\b(?:storm|drain|sewer|factory|outfall|river) outlets?\b/g, /\boutlets? (?:pipe|pipes|store|stores|mall)\b/g,
    /\b(?:sick|tired) (?:and tired |to death )?of\b/g, /\bsick and tired\b/g, /\bblood (?:drive|bank|pressure|donation)\b/g, /\bwater (?:bill|bills|meter|meters|main|mains|company|fountain|bottle|bottles|cooler|pressure|dept|department|board|supply)\b/g, /\bfactura del? agua\b/g,
    /\b(?:this|last|next|the|every|early|late|in|by) fall\b/g, /\bfall (?:leaves|season|festival|clean ?up|foliage|leaf)\b/g, /\b(?:baby|child|children|kids?)(?:'s|s)? (?:swings?|changing|carriage|stroller|crossing|care|proof|playground|park|bikes?|toys?|school|bus|area)\b/g, /\bday ?care\b/g,
    /\bshocked (?:at|that|to|by how|when)\b/g, /\bshock absorbers?\b/g, /\b(?:chicken|barbed|razor|mesh) wire\b/g, /\bwire (?:fence|fencing|basket|mesh|trash)\b/g, /\blying (?:about|to)\b/g, /\bheat(?:ed)? (?:argument|discussion)\b/g, /\bcar (?:wash|line|lines|port|alarm|alarms|show)\b/g, /\bpolice (?:man|men|woman)\b/g,
    /\b(?:cant|can't|cannot|can not|couldn't|trying to|try to|hard to|to) sleep\b/g, /\b(?:river|pond|lake) (?:cleanup|clean ?up|path|walk|trail|front)\b/g
  ];
  var AGO = /\b(?:ago|yesterday|last (?:night|week|month|year|spring|summer|winter|fall|january|february|march|april|may|june|july|august|september|october|november|december|monday|tuesday|wednesday|thursday|friday|saturday|sunday)|for (?:\w+ )?(?:days|weeks|months|years)|for a (?:week|month|year|while|long time)|since (?:last|monday|tuesday|wednesday|thursday|friday|saturday|sunday|january|february|march|april|may|june|july|august|september|october|november|the (?:summer|spring|fall))|used to|ayer|anoche|(?:semana|mes|ano) pasad[ao]|hace (?:\w+ )?(?:dias?|semanas?|mes|meses|anos?))\b/;
  var GONEBY = /\b(?:ago|yesterday|last (?:week|month|year|spring|summer|winter)|used to|ayer|(?:semana|mes|ano) pasad[ao])\b/;
  var MAYBE = /\b(?:could|someday|some day|one day|before (?:someone|somebody|a|an)|might|will get|going to (?:get|fall|trip)|gonna (?:get|fall|trip)|waiting to happen|worried|in case|risk|what if|would|if|nearly|almost|podria|podrian|algun dia|antes de que|se puede|pueden|puede (?:caer|caerse|lastimarse|haber)|si (?:alguien|un|una)|casi)\b/;
  var NOW = /\b(?:right now|now|just|help|hurry|please send|still|today|ahora|ahorita|hoy|acaba|acaban|ayuda|rapido)\b/;

  function has(t, k) { return !!(t.c && t.c[k]); }
  // two meanings within n words of each other; in order when asked; not across a word in "bar"
  function pair(T, a, b, n, order, bar) {
    for (var i = 0; i < T.length; i++) if (has(T[i], a)) for (var j = order ? i + 1 : Math.max(0, i - n); j <= i + n && j < T.length; j++) {
      if (j === i || !has(T[j], b)) continue;
      if (bar) { for (var m = Math.min(i, j) + 1, ok = true; m < Math.max(i, j); m++) if (has(T[m], bar)) ok = false; if (!ok) continue; }
      return [i, j];
    }
    return null;
  }
  function any(T, k) { return T.some(function (x) { return has(x, k); }); }

  function read(text) {
    var t = BASE.normal(text).replace(/'/g, "'"), hit = {}, line = false, why = [], es = 0, en = 0, power = false;
    MASK.forEach(function (p) { t = t.replace(p, " _ "); });
    var T = (t.match(/[a-z0-9_']+|[.!?;\n]/g) || []).slice(0, 420).map(function (w) { w = right(w); return { w: w, c: MEANS.get(w) }; });
    // "smells lik gass", "hott", "infront": put right above. u is the message with the words put right
    var u = " " + T.map(function (x) { return x.w; }).join(" ") + " ", ago = AGO.test(u), goneby = GONEBY.test(u), maybe = MAYBE.test(u), now = NOW.test(u), m, p;
    function add(k, w, old, guess) { if (guess) return; if (old && !now) { line = true; why.push(w + ", some time ago"); return; } hit[k] = 1; why.push(w); }
    function soft(w) { line = true; why.push(w); }
    function re(r) { return r.test(u); }

    // --- a person down
    if (re(/ (?:unconscious|unresponsive|inconsciente|passed out|past out|knocked out|black(?:ed|ing) out|desmayad[oa]s?|se desmayo|convulsiones|convulsionando|seizure|seizures|sobredosis|overdose|overdosed|overdosing|infarto) /) && any(T, "person")) add("injury", "a person unconscious", goneby);
    if (re(/ (?:(?:dead|naked|cold) (?:person|man|woman|guy|body|baby|child)|(?:a|the) body (?:in|on|under|by|near|behind|floating)|(?:cuerpo|cadaver) (?:en|tirado|flotando)|(?:hombre|mujer|persona|senor|senora) muert[oa]) /)) add("injury", "a body", goneby);
    if (re(/ (?:man|woman|person|guy|lady|kid|child|worker|someone|somebody|cyclist|pedestrian) down /) && !re(/ down (?:the (?:street|road|block|hill|sidewalk)|my|our) /)) add("injury", "a person down", goneby);
    T.forEach(function (x, i) {      // the person has to come first, with no thing between: "a person dumped a mattress lying in the road" is a mattress
      if (!has(x, "lie") && !(x.w === "on" && /^ on the (?:ground|floor) /.test(" " + T.slice(i, i + 4).map(function (y) { return y.w; }).join(" ") + " ")) && !(x.w === "en" && /^ en el (?:suelo|piso) /.test(" " + T.slice(i, i + 4).map(function (y) { return y.w; }).join(" ") + " "))) return;
      var j, who = -1, k; for (j = i - 1; j >= 0 && j >= i - 8; j--) { if (has(T[j], "object") || /^[.!?;]$/.test(T[j].w) || /^(?:dump|dumps|dumped|dumping|drops?|dropped|left|leaves|leaving|leave|throws?|threw|throwing|puts?|has|tira|tiran|dejo|dejaron|tiro|tiraron)$/.test(T[j].w)) break; if (has(T[j], "person")) { who = j; break; } }
      if (who < 0 && has(x, "lie")) for (j = i + 1; j < T.length && j <= i + 3; j++) if (/^(?:hombre|mujer|senor|senora|persona|muchacho|muchacha|anciano|anciana|abuelo|abuela|man|woman|person)$/.test(T[j].w)) who = j;
      if (who < 0) return;
      for (k = i + 1; k < T.length && k <= i + 3; k++) if (has(T[k], "object") && !/^(?:in|on|by|near|under|behind|next|en|junto|debajo|cerca|al|against|with)$/.test(T[i + 1].w)) return;
      for (k = Math.max(0, who - 4), j = false; k < T.length && k <= i + 9; k++) if (has(T[k], "road") || has(T[k], "vehicle") || has(T[k], "middle") || has(T[k], "dark") || /^(?:rain|bus|slumped|collapsed|sprawled|here|outside)$/.test(T[k].w)) j = true;
      if (j) add("injury", "a person lying in the road or on the ground", goneby); else soft("a person lying down");
    });
    if ((p = pair(T, "person", "sleep", 6, true, "object"))) { if (re(/ (?:sleep|sleeping|asleep|dormid[oa]|durmiendo) (?:in|on|en) (?:the |a |la |el )?(?:middle|medio|mitad|road|street|highway|tracks|calle|carretera|snow|nieve|crosswalk) /)) add("injury", "a person asleep in the road", goneby); else if (any(T, "road") || re(/ (?:outside|bench|park|shelter|afuera|parque|banco) /)) soft("a person asleep outside"); }
    // --- not moving, not waking, not breathing
    if (any(T, "person") || re(/ (?:he's|she's|hes|shes|i|me|my|mi) /)) {
      var NOT = "(?:not|isn't|isnt|aint|ain't|don't|dont|doesn't|doesnt|won't|wont|can't|cant|cannot|can not|never|stopped|quit|barely|hardly|no|trouble|hard time)(?: \\w+)?";
      if (new RegExp(" " + NOT + " (?:wake|waking|awake|breathing|breathe|conscious) ").test(u) && !re(/ breathe? (?:easy|clean|fresh)| (?:fumes|exhaust|dust|smoke from) /)) add("injury", "a person not waking or not breathing", goneby);
      if (new RegExp(" " + NOT + " (?:moving|move|get up|getting up|stand up|standing up)(?! (?:his|her|their|the|my|our|its|a|your|these|this|those|to|over|onto|from|car|cars|it|them|bins?|barrels?) )").test(u) && !re(/ (?:traffic|line|cars?|trucks?|bus|van)(?: \w+)? (?:not|isn't|isnt|aren't|arent|won't|wont) (?:\w+ )?mov/)) add("injury", "a person not moving", goneby);
      if (re(/ no (?:se |me |nos |lo |la )?(?:puede |puedo |pueden |quiere )?(?:respira|respirar|respirando|despierta|despertar|reacciona|levantar|levantarse|levanta|mueve|mover|moverse) /) && !re(/ no (?:\w+ )?(?:\w+ )?(?:mueve|mover|levanta|levantar) (?:el|la|los|las|su|sus|basura) /)) add("injury", "una persona que no despierta o no se mueve", goneby);
      if ((any(T, "lie") || any(T, "fall") || re(/ fall /) || any(T, "elder")) && (new RegExp(" " + NOT + " (?:responding|respond|answering|answer|talk|talking|speak|speaking" + (any(T, "lie") || any(T, "fall") ? "|walk" : "") + ") ").test(u) || re(/ no (?:me |nos )?(?:puede )?(?:responde|contesta|habla|hablar) /))) add("injury", "a person who does not answer", goneby);
    }
    if (re(/ (?:lips|labios|face) (?:\w+ ){0,2}(?:blue|purple|azul|azules|morad[oa]s?) /)) add("injury", "blue lips", goneby);
    if (re(/ (?:hit|hitt|struck) (?:by|bye|buy|bya|bi) (?:a |the |an |some )?(?:\w+ )?(?:car|truck|bus|van|suv|train|motorcycle|bike|scooter|driver) /) && any(T, "person") && !re(/ (?:sign|pole|dog|cat|deer|my car|parked|fence|hydrant|tree) /)) add("injury", "a person hit by a car", ago);
    if (re(/ (?:hasn't|hasnt|haven't|havent|has not|have not|nobody has|no one has) (?:\w+ )?(?:come out|been seen|answered|opened|(?:seen|heard from) (?:him|her|my|the (?:man|woman|old|lady|neighbor|tenant))) /) && re(/ (?:days?|weeks?|smell|worried|door|week) /) && any(T, "person") && !re(/ (?:landlord|city|crew|plow|sweeper) /)) add("injury", "someone not seen for days");
    // --- a fall, blood
    T.forEach(function (x, i) {
      var word = x.w; if (!has(x, "fall") && !(word === "fall" && !re(/ (?:people|always|every|often|could|leaves) /)) && !(word === "callo" && i && T[i - 1].w === "se")) return;
      var j, who = -1; for (j = i - 1; j >= 0 && j >= i - 6; j--) { if (has(T[j], "object") || (has(T[j], "struct") && !has(T[j], "person"))) break; if (has(T[j], "person")) { who = j; break; } }
      if (who < 0) for (j = i + 1; j < T.length && j <= i + 4; j++) { if (has(T[j], "object") || has(T[j], "struct")) break; if (has(T[j], "person") && /^(?:cayo|callo|cayeron|resbalo|tropezo)$/.test(word)) { who = j; break; } }
      if (who < 0) return;
      var up = false, bad = false; for (j = i + 1; j < T.length && j <= i + 7; j++) if (has(T[j], "height")) up = true;
      for (j = Math.max(0, i - 12); j < T.length && j <= i + 16; j++) if (has(T[j], "hurt") && (has(T[j], "blood") || /^(?:hurt|injured|pain|dolor|herid[oa])$/.test(T[j].w) || any(T, "hurtpart"))) bad = true;
      if (/ (?:can't|cant|cannot|can not|not) (?:\w+ )?(?:get up|stand|move|walk|getting up|feel) | no (?:se )?(?:puede )?(?:levantar|levantarse|parar|pararse|caminar|mover|moverse) /.test(u)) bad = true;
      if (up || bad) add("injury", "a person who fell and is hurt, or fell from a height", ago, maybe && !now); else if (!maybe) { if (now) add("injury", "a person who just fell", ago); else soft("a person fell"); }
    });
    if (any(T, "blood")) { if (pair(T, "person", "blood", 10) || pair(T, "blood", "hurtpart", 6) || re(/ (?:blood|bleeding) (?:\w+ )?(?:everywhere|badly|bad|a lot|alot|heavily) | (?:mucha|harta) sangre | (?:won't|wont|not|can't) stop bleeding /)) add("injury", "blood", ago); else soft("blood"); }
    if (re(/ (?:atropello|atropellaron|atropellad[oa]) /) && !re(/ (?:perro|gato|animal|casi) /)) add("injury", "a person hit by a car", ago);
    // --- people sick, and heat; the alarm
    var cold = re(/ (?:no|sin|without|lost|broken|isn't|isnt|not) (?:any |the |hay |tenemos |have |have any |working |hay )?(?:heat|heating|calefaccion|calentador|boiler|furnace) | (?:heat|heating|boiler|furnace) (?:is |has been |was |went )?(?:off|out|broken|not|hasn't|isn't|doesn't|won't) |turn(?:ed)? off the heat | calefaccion (?:no|esta dañada) /);
    var ill = any(T, "sick") || re(/ (?:pain (?:of|in)(?: \w+)? head|heads? (?:hurt|hurts|hurting|ache|aches|aching)|throwing up|threw up|passed out|dolor(?:es)? de cabeza|duele la cabeza|nos sentimos mal|se sienten? mal|me siento mal|feel(?:ing)? (?:weird|funny|bad|ill|sleepy|weak|awful)|got sick) /);
    if (ill && any(T, "heat") && !cold && !re(/ (?:noise|noisy|loud|ruido|bangs?) /)) add("co", "someone sick, and a heater, stove or generator");
    else if (ill && re(/ (?:everyone|everybody|all of us|we all|the whole|both|toda la familia|todos|whole family|my (?:kids|children|family)|mis hijos|we are|we're|all my) /) && re(/ (?:house|home|apartment|building|room|inside|basement|floor|office|casa|apartamento|edificio|cuarto|adentro|woke|despertamos) /)) { if (re(/ (?:trash|garbage|dumpster|sewer|sewage|smoke|paint|bar|music|basura|mold|moldy|rat|rats|mice|marijuana|weed|cigarette) /)) soft("several people sick"); else add("co", "several people sick at once indoors"); }
    if (any(T, "monoxide") && (any(T, "alarm") || ill || re(/ (?:leak|smell|going off|goes off|high) /)) && !re(/ (?:free|install|request|where can|need a|get a|give|battery|batteries|instalar|gratis) /)) add("co", "a carbon monoxide alarm");
    if (re(/ co2? (?:gas )?(?:alarm|alarms|detector|alarma) | (?:alarm|detector|alarma) (?:\w+ ){0,4}co2? /) && !re(/ (?:free|install|request|where can|need a|get a|battery|batteries) /)) add("co", "a carbon monoxide alarm");
    // --- gas
    if ((p = pair(T, "smell", "gas", 6)) && !re(/ (?:exhaust|diesel|idling|gasoline|mower) /)) add("gas", "a smell of gas");
    if (re(/ smell has (?:in|from|coming|at|by|inside) /)) add("gas", "a smell of gas");
    if (re(/ (?:rotten|podridos?) (?:eggs?|huevos?) | huevos? podridos? /) && any(T, "smell")) add("gas", "a smell of rotten eggs");
    if (re(/ gas (?:\w+ )?(?:leak|leaking|leaks|hissing|escaping|fuga) | (?:fuga|escape|escapando|sale|saliendo) (?:de |el |mucho )*gas | (?:tubo|tuberia|linea|line|pipe) (?:de |del )?gas (?:\w+ )?(?:rot[oa]|broke|broken|hit|cut|snapped) | (?:rompio|rompieron|broke|cut|hit|struck|ruptured) (?:the |a |la |el |un |una )?(?:\w+ )?(?:de |del )?gas(?: line| pipe| main)? /)) add("gas", "a gas leak");
    // --- fire
    if (re(/ (?:have|has|got|having|is|are|there's|theres|big|a|on|caught|see|start|started|started a|huge) fire (?!word)/) && !re(/ (?:a|the) fire _| (?:permit|code|ban|risk|hazard) /)) add("fire", "a fire", goneby);
    if (re(/ (?:on|brush|a|the) fir (?!tree)/) && re(/ (?:spread\w*|smoke|help|floor|on fir|brush) /)) add("fire", "a fire", goneby);
    if (re(/ (?:quemando|incendiando|ardiendo) /)) add("fire", "algo se quema", goneby);
    if (re(/ (?:huele|olor|oler) (?:\w+ )?a (?:quemado|humo) /)) add("fire", "huele a quemado", ago);
    if (re(/ (?:hay|ay|un|en|agarro|prendio|cogio|tiene|con|salio|veo|prendieron) (?:un |mucho |el )?(?:fuego|incendio|llamas) /) && !maybe) add("fire", "fuego", ago);
    if (re(/ humo /)) { if (pair(T, "building", "building", 1) || any(T, "building") || re(/ (?:mucho|negro|sale|saliendo) /)) { if (re(/ (?:cigarr\w*|restaurante|autobus|guagua|bus|marihuana|asador|vecino fuma) /)) soft("humo"); else add("fire", "humo de una casa", ago); } else soft("humo"); }
    if (re(/ (?:flames|burning) /) && !re(/ burning (?:_ )?(?:leaves|wood|question|trash every) /)) { if ((m = T.findIndex(function (x) { return x.w === "burning"; })) >= 0 && !T.slice(Math.max(0, m - 5), m + 6).some(function (x) { return has(x, "building") || has(x, "electric") || has(x, "object"); }) && !re(/ flames /)) soft("something burning"); else if (!re(/ (?:eyes?|eys) (?:\w+ )?(?:burning) /)) add("fire", "something burning", ago); }
    // --- wires, and water near electricity
    var telecom = re(/ (?:verizon|cox|comcast|xfinity|internet|phone|telephone|tv|television|fiber|telefono) /);
    if ((p = pair(T, "wire", "downish", 6)) && !re(/ (?:hanging|dangling|hung|colgando|colgados?) (?:from|on|off|over|de|en) (?:the |our |some |los |las |el )?(?:\w+ )?(?:wire|wires|cable|cables) /)) { if (telecom && !any(T, "spark")) soft("a cable down"); else add("wire", "a wire down or hanging", ago); }
    if (re(/ (?:wire|wires|cable|cables) (?:is |are |just |laying |lying )?(?:on|in|across|en) (?:the |la |el |my |our )?(?:ground|floor|street|road|sidewalk|yard|driveway|suelo|piso|calle|acera) /) && !telecom) add("wire", "a wire on the ground", ago);
    if (re(/ (?:live|down|downed) (?:power |electric )?(?:wire|wires|cable|line|lines) /) && !telecom) add("wire", "a live wire", ago);
    if (re(/ (?:pole|poles|poste|postes) (?:\w+ ){0,4}(?:buzzing|humming|(?:leaning|resting|fell|down|fallen|cayo|inclinado) (?:on|against|onto|sobre|encima de|contra) (?:\w+ )?(?:house|roof|car|building|home|garage|casa|techo|carro)|about to fall|a punto de caer\w*) /) && !re(/ (?:sign|basketball|flag) pole /)) add("wire", "a pole coming down", ago);
    if (any(T, "spark")) { if (any(T, "electric") || any(T, "wire") || re(/ (?:_|transformer|pole|poste|transformador|box|caja|meter|train|ceiling|light|luz|foco|switch) /)) add("wire", "sparks", ago); else soft("sparks"); }
    if (any(T, "water") && re(/ (?:power strip|extension cords?|smoke detector|plugs? (?:of|in|on) (?:the |my )?(?:wall|electric\w*|kitchen)|wall plugs?|(?:lights?|_) (?:\w+ ){0,3}(?:blinking|flickering|buzzing|popping)) /)) { power = true; add("water", "water near electricity", ago && !now); }
    if (pair(T, "water", "electric", 9) || re(/ (?:agua|water) (?:\w+ ){0,7}(?:fuse|breaker|electric\w*) (?:box|panel) | caja de (?:los |la )?(?:breakers?|luz|fusibles|electricidad) (?:\w+ ){0,6}agua | agua (?:\w+ ){0,7}caja de (?:los |la )?(?:breakers?|luz|fusibles|electricidad) |(?:agua|water|leaking|leak|dripping|goteando|gotera) (?:\w+ ){0,6}(?:lampara|ceiling fan|light (?:fixture|bulb|switch)|ceiling light|foco|chandelier) /)) { power = true; add("water", "water near electricity", ago && !now); }
    if (re(/ (?:shock|zapped|electrocuted|electric shock) /) && !re(/ (?:sticker|price|culture|in|to|a) shock (?:at|about|that|when i) /) && !re(/ shock(?:ed)? (?:at|that) /)) { if (re(/ (?:got|get|gets|gave|gives|getting|felt|feel|zapped|electrocuted|electric) /)) { power = true; add("wire", "an electric shock", ago); } }
    if (re(/ shocks? (?:me|us|you|him|her|my|people) /)) { power = true; add("wire", "an electric shock", ago); }
    if (re(/ (?:me|le|nos) (?:dio|da|pego|paso) (?:un[a]? |la )?(?:corriente|calambre|corrientazo|descarga|toque) /)) { power = true; add("wire", "una descarga", ago); }
    // --- a car or a person in the water
    T.forEach(function (x, i) {
      if (!has(x, "vehicle")) return;
      for (var j = i + 1, inn = false, k; j < T.length && j <= i + 9; j++) {
        k = T[j].w; if (/^(?:in|into|inside|under|off|sinking|sank|went|drove|submerged|al|en|dentro|hundio|hundiendo|cayo|callo|flotando|floating)$/.test(k)) inn = true;
        if (/^(?:splashed|splash|puddle|hose|wash|washing|by|charco)$/.test(k)) return;
        if (k === "underwater" || k === "submerged" || k === "sinking" || k === "hundio" || k === "hundiendo" || (inn && (has(T[j], "river") || /^(?:water|agua|floodwater)$/.test(k)))) { add("collapse", "a car in the water", ago, false); return; }
      }
    });
    if (re(/ (?:stuck|trapped|stalled|stranded|floating|atascad[oa]|atrapad[oa]s?|flotando|varad[oa]) /) && any(T, "vehicle") && re(/ (?:water|flood|flooded|flooding|floodwater|agua|inundad[oa]|inundacion|underpass) /)) add("water", "a car stuck in floodwater", ago);
    if (re(/ (?:drowning|drown|drowned|ahogando|ahogandose|se ahoga|se ahogo) /) && !re(/ drowning in (?:trash|garbage|debt|noise|paper|leaves|_) /)) add("collapse", "someone drowning", goneby, maybe && !re(/ (?:drowning|ahogando|ahogandose) /));
    T.forEach(function (x, i) {
      if (!has(x, "person")) return;
      for (var j = i + 1, inn = false, k; j < T.length && j <= i + 9; j++) {
        k = T[j].w; if (/^(?:fishing|fish|swimming|boat|boats|boating|kayak|kayaking|dumping|dumps|dumped|throwing|throws|threw|washing|feeding|rowing|skating|walking|paddling|pescando|nadando|tirando|tira|tiran|tiro|by|near|along|cerca)$/.test(k) || has(T[j], "object")) return;
        if (/^(?:in|into|through|al|en|inside|dentro)$/.test(k)) inn = true;
        if (inn && (has(T[j], "river") || (k === "ice" && re(/ through (?:the )?ice /)) || (/^(?:water|agua)$/.test(k) && re(/ (?:fell|jumped|swim|help|stuck|trapped|cayo|callo|salir|go out|get out|ayuda) /)))) { add("collapse", "a person in the water", ago, maybe && !now); return; }
      }
    });
    if (any(T, "vehicle") && re(/ (?:in|inside|en|dentro) (?:the |del |el |de )?(?:water|agua|river|rio|canal) /) && re(/ (?:people|driver|person|someone|woman|man|kids|gente|personas?|senora?|mujer|hombre) /) && !re(/ (?:by|splashed|dumping) /)) add("collapse", "a car in the water with someone in it", ago);
    // --- a child, or someone old and confused, alone
    var little = re(/ (?:small|little|tiny|young|baby|toddler|infant|bebe|pequen[oa]s?|chiquit[oa]|nene|nena|(?:one|two|three|four|five|six|2|3|4|5|6) (?:years?|yr)) /), lone = false;
    T.forEach(function (x, i) {
      if (!has(x, "smallkid")) return;
      var s = " " + T.slice(i, i + 13).map(function (y) { return y.w; }).join(" ") + " ", b = " " + T.slice(Math.max(0, i - 4), i).map(function (y) { return y.w; }).join(" ") + " ";
      if (/ (?:alone|by (?:himself|herself|themselves|itself|him self|her self|them selves)|unattended|unsupervised|wandering|(?:no|not|without|without any|not have|not have a|has no|with no) (?:\w+ )?(?:parents?|adults?|grown ?ups?|mother|mom|mama|father)|(?:nobody|no one|noone) (?:with|around|watching|there)|is lost|solit[oa]s?|sol[oa]s?|perdid[oa]s?|sin (?:sus? |un |una )?(?:padres|mama|papa|madre|adulto|nadie)|no (?:aparecen?|estan) (?:sus? )?(?:padres|mama|papa|madre)|is only in|only in the (?:street|road)) /.test(s) || / (?:lost|abandoned|unattended|perdid[oa]) (?:\w+ )?$/.test(b)) lone = true;
    });
    if (!lone && re(/ (?:toddler|baby|infant|bebe|(?:little|small|tiny) (?:boy|girl|kid|child)|(?:nin[oa]) (?:pequen[oa]|chiquit[oa])) (?:\w+ ){0,5}(?:in|on|into|en|down|crawling) (?:\w+ ){0,4}(?:street|road|highway|traffic|calle|carretera) /) && !re(/ (?:stroller|swing|crossing|cross|sign) /)) lone = true;
    if (re(/ (?:found|encontre|encontramos|hallamos) (?:a |an |this |un |una |al )?(?:\w+ )?(?:child|toddler|baby|infant|girl|boy|kid|nin[oa]|bebe) /) && !re(/ (?:shoe|shoes|hat|coat|mitten|bike|toy|doll|jacket) /)) lone = little = true;
    if (lone && !re(/ leave (?:me|us|them) alone /)) { if (re(/ (?:school|crosswalk|escuela|cross|crossing) /) && !little && !re(/ (?:crying|dark|cold|llorando|hours|lost|night) /)) soft("children on their own"); else add("injury", "a child alone", goneby, maybe && !now && !little); }
    else if (pair(T, "smallkid", "crying", 4) && re(/ (?:hours|outside|street|afuera|calle|help|dark) /)) add("injury", "a child crying", goneby);
    if (pair(T, "smallkid", "vehicle", 9) && re(/ (?:locked|left|hot|windows|encerrad[oa]|dejaron|dejado|dejo|ventanas|cerrad[oa]s?|calor|unattended|sol[oa]) /) && !re(/ (?:speeding|hit|bus|stop|drives?|play|playing|turn|lane) /)) add("injury", "a child shut in a car", goneby, maybe && !now);
    if (re(/ (?:dementia|alzheimers?|demencia|confused|confundid[oa]|desorientad[oa]) /) && re(/ (?:left|missing|find|wander\w*|wandering|lost|outside|gone|walked|street|road|salio|encontramos|encuentro|encontrar|perdio|perdid[oa]|afuera|calle|knows?|sabe) /) && (any(T, "person") || any(T, "elder"))) add("injury", "someone confused or missing", goneby);
    if ((any(T, "elder") || re(/ old (?:man|woman|lady|guy|person) /)) && re(/ (?:lost|wandering|perdid[oa]|doesn't know where|dont know where|don't know where|no sabe donde|in (?:his|her) (?:pajamas|nightgown|underwear)|barefoot|descalz[oa]) /)) add("injury", "an old person lost", goneby);
    // --- someone threatening, breaking in, beating
    if (re(/ (?:breaking|break|brakeing|kicking|kick|smashing|climbing|forcing|get|getting) (?:in|into|down|through|open)(?: to)? (?:\w+ ){0,3}(?:house|home|door|apartment|window|building|place|store) /) && re(/ (?:is|are|he's|hes|she's|shes|they're|theyre|trying|someone's|now|there's|theres) /) && !re(/ (?:can't|cant|key|keys|locked out|help me get) /)) add("violence", "someone breaking in", ago);
    if (re(/ (?:going to|gonna|gona|goin to|wants to|want to|trying to|tried to|threatening to|threatened to|says he will|will) (?:kill|shoot|stab|murder|hurt) (?:me|us|him|her|them|my|everyone|everybody|people|someone|his|the) /) && !re(/ (?:tax|taxes|business|grass|tree|trees|drivers?|cars?|speeding|intersection|sidewalk|ice) /)) add("violence", "a threat to kill", goneby);
    if (re(/ (?:hitting|beating|punching|choking|strangling|attacking|stabbing|kicking|dragging) (?:\w+ )?(?:her|him|me|woman|man|wife|girlfriend|boyfriend|husband|kid|kids|child|baby|girl|boy|someone|somebody|lady|mother|son|daughter|person) /)) add("violence", "someone being beaten", goneby);
    if (re(/ (?:(?:me|nos|lo|la|le) (?:quieren?|van?|va|quiso) (?:a )?(?:matar|disparar|apunalar)|(?:quieren?|va|van) (?:a )?matar(?:me|nos|lo|la|se)?|(?:me|nos) (?:esta |estan )?amenaza(?:ndo|n)?|(?:rompiendo|tumbando|forzando|pateando) (?:la |una |mi )?(?:puerta|ventana)|(?:golpeando|pegando|pegandole|golpea|pegan|ahorcando) (?:a |le a )?(?:su |una? |la |mi )?(?:esposa|mujer|nin[oa]|senora|novia|hij[oa]|hombre|persona|muchach[oa]|mama)|auxilio|socorro|disparos|disparando|dispararon|estan robando|(?:gritando|grita|gritos) (?:\w+ ){0,3}(?:ayuda|auxilio)) /)) add("violence", "violencia", goneby);
    if (re(/ (?:with|has|have|got|holding|waving|pulled|pointing|con|tiene|saco|carrying) (?:a |an |un |una |the |his )?(?:big |large )?(?:knife|gun|pistol|machete|pistola|cuchillo|navaja|rifle|arma) /) && any(T, "person") && !re(/ (?:water gun|toy|nerf|graffiti|mural|painted|nail gun|caulk|glue gun|juguete) /)) add("violence", "a weapon", goneby);
    if (re(/ (?:screaming|yelling|crying|calling|shouting) (?:\w+ )?(?:for )?help /)) add("violence", "someone calling for help", goneby);
    // --- something coming down, on people or in on them
    T.forEach(function (x, i) {
      if (!has(x, "struct")) return;
      for (var j = Math.max(0, i - 4), g = -1; j < T.length && j <= i + 6; j++) if (j !== i && has(T[j], "gives") && (j > i || /^(?:cayo|callo|cayendo|derrumbo|derrumbando|colapso|hundiendo|collapsed)$/.test(T[j].w))) { g = j; break; }
      if (g < 0) return;
      if (T.slice(Math.min(i, g), Math.max(i, g)).some(function (y) { return has(y, "person"); })) return;      // "a man fell off the roof" is a fall
      var s = " " + T.slice(Math.max(i, g)).slice(0, 16).map(function (y) { return y.w; }).join(" ") + " ";
      if (/ (?:people|persons?|someone|somebody|workers?|kids?|child|children|man|woman|gente|personas?|obreros?|trabajador(?:es)?|trapped|atrapad[oa]s?|debajo|underneath|adentro|inside) /.test(s) || / (?:on|onto|on top of|over|encima de|sobre|en) (?:\w+ ){0,2}(?:car|cars|truck|house|bed|street|sidewalk|carro|carros|casa|cama|calle|acera) /.test(s)) add("collapse", "something collapsed on or near people", ago, maybe && !now);
      else if (/^(?:collapsing|falling|caving|sagging|cracking|buckling|cayendo|derrumbando|hundiendo|colapsando)$/.test(T[g].w) && /^(?:ceiling|roof|building|house|floor|deck|balcony|techo|edificio|casa|piso|balcon|scaffold|scaffolding|crane|wall|pared)$/.test(x.w)) { if (now || / (?:pieces|chunks|pedazos) /.test(s)) add("collapse", "something coming down now", false); else soft("something may come down"); }
    });
    if (re(/ (?:a|the|my|one|un|el) (?:car|truck|bus|van|suv|person|man|woman|kid|child|carro|camion|hombre|nino) (?:just |is |has |se )?(?:went|fell|fallen|drove|dropped|sank|cayo|callo|hundio) (?:down |right )?(?:in|into|inside|through|en|al) (?:the |a |that |el |un )?(?:\w+ )?(?:hole|sinkhole|manhole|hueco|hoyo|socavon|alcantarilla) /)) add("collapse", "a car or a person in a hole", ago, maybe && !now);
    if (re(/ (?:trapped|atrapad[oa]s?|buried|crushed|pinned) /) && any(T, "person") && !re(/ (?:trash|snow around|animal|cat|raccoon|bird|squirrel|gato|perro) /)) add("collapse", "a person trapped", goneby, maybe && !now);

    T.forEach(function (x) { if (/^(?:el|la|los|las|un|una|de|del|se|esta|estan|hay|ay|en|mi|su|y|que|con|no se)$/.test(x.w)) es++; else if (/^(?:the|a|is|are|my|in|on|and|of|there|it|to|was|at|has|have|he|she|we)$/.test(x.w)) en++; });
    return { hit: hit, line: line, why: why, power: power, es: es > en };
  }

  var ORDER = ["gas", "co", "wire", "fire", "injury", "violence", "collapse", "water", "distress"], RANK = { none: 0, unsure: 1, emergency: 2 }, check = BASE.check, lines = BASE.lines;
  function sense(texts) {
    var out = { hit: {}, line: false, why: [], power: false, es: false };
    [].concat(texts == null ? [] : texts).forEach(function (t) { if (t == null || !String(t).trim()) return; var r = read(String(t).slice(0, 4000)); Object.keys(r.hit).forEach(function (k) { out.hit[k] = 1; }); out.line = out.line || r.line; out.why = out.why.concat(r.why); out.power = out.power || r.power; out.es = out.es || r.es; });
    return out;
  }
  BASE.sense = sense; BASE.senseWord = right; BASE.SENSE = VERSION;
  BASE.check = function (texts, picked, matched, lang) {
    var r = check(texts, picked, matched, lang), s, cats, out;
    try { s = sense(texts); } catch (e) { return r; }      // this reading failed: the first one stands
    cats = ORDER.filter(function (k) { return s.hit[k] || (r.level === "emergency" && r.categories.indexOf(k) >= 0); });
    if (Object.keys(s.hit).length) {
      out = Object.assign({}, r, { level: "emergency", categories: cats, why: r.why.concat(s.why.map(function (w) { return "sense: " + w; })) });
      if (r.level !== "emergency" && r.categories.indexOf("distress") >= 0) out.categories = cats.concat("distress");      // a hard time, and a danger beside it: 988 stays
    } else if (s.line && RANK[r.level] < 1) out = Object.assign({}, r, { level: "unsure", categories: [], why: r.why.concat(s.why.map(function (w) { return "sense: " + w; })) });
    else return r;
    if (s.power) out.power = true;
    if (s.es && !out.said_in) out.said_in = "es";      // misspelled Spanish may not be read as Spanish: the words beside the alarm come in both
    return out;
  };
  // water by an outlet has its own words: the flood line talks of driving
  var POWER = { en: "Water near anything electrical, or a shock? Don't touch it, and stay out of the water. Get everyone away from it and call 911.", es: "¿Agua cerca de algo eléctrico, o una descarga? No lo toque ni pise el agua. Aleje a todos y llame al 911." };
  BASE.lines = function (r, lang, city) {
    var L = lines(r, lang, city); if (!r.power) return L;
    return [POWER.en].concat(lang === "es" || r.said_in === "es" ? [POWER.es] : []).concat(L);
  };
})(typeof window !== "undefined" ? window : globalThis);
