"""
OceanEye AI - Offline Marine Knowledge Base

Contains 200 distinct educational questions and concise answers.
Question matching supports common paraphrases and terminology variants.
This is curated educational content, not a substitute for scientific review.
"""

import re
from difflib import SequenceMatcher

KNOWLEDGE_ENTRIES = [
    {
        "category": "Marine Pollution Fundamentals",
        "question": "What does marine pollution mean?",
        "answer": "Marine pollution is the introduction of substances or energy into seas and oceans that can harm organisms, habitats, or ecosystem processes."
    },
    {
        "category": "Marine Pollution Fundamentals",
        "question": "Which human activities are major sources of ocean pollution?",
        "answer": "Major sources include poorly managed waste, wastewater discharge, agriculture, industry, shipping, fishing, and coastal development."
    },
    {
        "category": "Marine Pollution Fundamentals",
        "question": "How does pollution travel from land into the sea?",
        "answer": "Rain and rivers can carry litter, chemicals, nutrients, and sediment from streets, farms, and settlements into estuaries and coastal waters."
    },
    {
        "category": "Marine Pollution Fundamentals",
        "question": "What is a point source of marine pollution?",
        "answer": "A point source is a pollution input from a clearly identifiable location, such as a discharge pipe or industrial outlet."
    },
    {
        "category": "Marine Pollution Fundamentals",
        "question": "What is non-point source pollution?",
        "answer": "Non-point source pollution comes from diffuse sources across an area, such as runoff from roads, farms, and urban surfaces."
    },
    {
        "category": "Marine Pollution Fundamentals",
        "question": "How can excess nutrients damage coastal water?",
        "answer": "Excess nitrogen and phosphorus can stimulate algal growth; when algae decompose, oxygen may be depleted and aquatic life can be stressed."
    },
    {
        "category": "Marine Pollution Fundamentals",
        "question": "What is eutrophication?",
        "answer": "Eutrophication is nutrient enrichment of water that can cause excessive plant or algal growth and, in some cases, low-oxygen conditions."
    },
    {
        "category": "Marine Pollution Fundamentals",
        "question": "Why is untreated wastewater a marine concern?",
        "answer": "Wastewater may carry pathogens, nutrients, organic matter, medicines, and other contaminants that can affect water quality and ecosystems."
    },
    {
        "category": "Marine Pollution Fundamentals",
        "question": "How can agricultural runoff affect marine habitats?",
        "answer": "Runoff can carry fertilizers, pesticides, and soil into waterways, potentially contributing to eutrophication, toxicity, and sedimentation."
    },
    {
        "category": "Marine Pollution Fundamentals",
        "question": "What are persistent organic pollutants?",
        "answer": "Persistent organic pollutants are chemicals that resist environmental breakdown, can travel long distances, and may accumulate in organisms."
    },
    {
        "category": "Marine Pollution Fundamentals",
        "question": "How does oil pollution affect seawater?",
        "answer": "Oil pollution can result from vessel or tanker accidents, offshore operations, leaks, and some land-based discharges. Oil can spread across the surface, coat organisms, affect feathers and fur, and expose marine habitats to toxic compounds."
    },
    {
        "category": "Marine Pollution Fundamentals",
        "question": "What is marine noise pollution?",
        "answer": "Marine noise pollution is excessive or disruptive underwater sound, often from vessels, construction, or sonar, that can interfere with animal communication and behaviour."
    },
    {
        "category": "Marine Pollution Fundamentals",
        "question": "What is thermal pollution in coastal waters?",
        "answer": "Thermal pollution is a human-caused change in water temperature, for example from heated industrial discharge, that can stress temperature-sensitive organisms."
    },
    {
        "category": "Marine Pollution Fundamentals",
        "question": "How can artificial light affect coastal wildlife?",
        "answer": "Artificial light can alter navigation, feeding, migration, and nesting behaviour in species such as sea turtles and seabirds."
    },
    {
        "category": "Marine Pollution Fundamentals",
        "question": "Why is sediment pollution harmful to reefs?",
        "answer": "Excess suspended sediment can reduce light, settle on corals, smother organisms, and interfere with feeding and growth."
    },
    {
        "category": "Marine Pollution Fundamentals",
        "question": "What is a marine pollutant?",
        "answer": "A marine pollutant is any substance or form of energy entering the marine environment at levels or in ways that cause or risk adverse effects."
    },
    {
        "category": "Marine Pollution Fundamentals",
        "question": "Why are estuaries vulnerable to pollution?",
        "answer": "Estuaries receive water from rivers and the sea, so they can collect land-based contaminants while supporting sensitive nursery habitats."
    },
    {
        "category": "Marine Pollution Fundamentals",
        "question": "How does shipping contribute to ocean pollution?",
        "answer": "Shipping can contribute through lost cargo, waste discharges, fuel and oil releases, underwater noise, and the spread of non-native species."
    },
    {
        "category": "Marine Pollution Fundamentals",
        "question": "Why is pollution prevention better than cleanup?",
        "answer": "Preventing waste and contaminants at their source usually reduces environmental exposure more effectively than trying to remove dispersed pollution later."
    },
    {
        "category": "Marine Pollution Fundamentals",
        "question": "How do scientists monitor marine water quality?",
        "answer": "Scientists collect water, sediment, and biological samples and measure indicators such as nutrients, contaminants, turbidity, oxygen, and microbial levels."
    },
    {
        "category": "Plastic Pollution and Surface Detection",
        "question": "How does plastic waste reach the ocean?",
        "answer": "Plastic reaches the ocean through rivers, storm drains, wind, coastal littering, fishing and shipping activities, and poorly controlled waste systems."
    },
    {
        "category": "Plastic Pollution and Surface Detection",
        "question": "What is the difference between macroplastic and microplastic?",
        "answer": "Macroplastics are larger visible plastic items, while microplastics are generally plastic particles smaller than five millimetres."
    },
    {
        "category": "Plastic Pollution and Surface Detection",
        "question": "Why can plastic remain in the marine environment for a long time?",
        "answer": "Many common plastics break into smaller pieces rather than fully biodegrading quickly under marine conditions, so debris can persist for long periods."
    },
    {
        "category": "Plastic Pollution and Surface Detection",
        "question": "What is plastic fragmentation?",
        "answer": "Fragmentation is the physical breakdown of larger plastic items into smaller pieces through sunlight, waves, abrasion, and other environmental processes."
    },
    {
        "category": "Plastic Pollution and Surface Detection",
        "question": "Why are plastic bags dangerous to marine animals?",
        "answer": "Bags can be mistaken for food or cause entanglement, obstruction, or injury when animals ingest or encounter them."
    },
    {
        "category": "Plastic Pollution and Surface Detection",
        "question": "How can abandoned fishing gear harm wildlife?",
        "answer": "Lost nets, lines, and traps can continue catching or entangling animals, a problem often called ghost fishing."
    },
    {
        "category": "Plastic Pollution and Surface Detection",
        "question": "What is plastic ingestion?",
        "answer": "Plastic ingestion occurs when an animal swallows plastic pieces, intentionally or by mistaking them for prey or consuming contaminated food."
    },
    {
        "category": "Plastic Pollution and Surface Detection",
        "question": "What is marine animal entanglement?",
        "answer": "Entanglement occurs when an animal becomes caught in debris such as fishing line, netting, straps, or plastic packaging, potentially restricting movement or causing injury."
    },
    {
        "category": "Plastic Pollution and Surface Detection",
        "question": "Can surface images detect all marine plastic pollution?",
        "answer": "No. Images show only visible material within the camera's view; submerged, buried, transparent, tiny, or obscured debris may not be detected."
    },
    {
        "category": "Plastic Pollution and Surface Detection",
        "question": "Why are floating plastics easier to observe than submerged debris?",
        "answer": "Floating items are closer to the surface and may have stronger visual contrast, while submerged debris can be hidden by depth, turbidity, vegetation, or low light."
    },
    {
        "category": "Plastic Pollution and Surface Detection",
        "question": "How does sunlight affect floating plastic?",
        "answer": "Ultraviolet radiation can weaken some plastics and contribute to weathering and fragmentation, while surface heating and wave action also influence degradation."
    },
    {
        "category": "Plastic Pollution and Surface Detection",
        "question": "What is biofouling on marine plastic?",
        "answer": "Biofouling is the growth or accumulation of organisms on a plastic surface, which can change its appearance, weight, and buoyancy."
    },
    {
        "category": "Plastic Pollution and Surface Detection",
        "question": "Why is plastic recycling alone not enough?",
        "answer": "Recycling systems have limits, and some materials are difficult to collect or process; reducing unnecessary plastic use and improving product design are also important."
    },
    {
        "category": "Plastic Pollution and Surface Detection",
        "question": "What is source reduction in plastic management?",
        "answer": "Source reduction means preventing plastic waste before it is created, for example through reuse, refill systems, durable products, and less packaging."
    },
    {
        "category": "Plastic Pollution and Surface Detection",
        "question": "How can plastic additives matter in the ocean?",
        "answer": "Some plastics contain additives such as colourants, plasticizers, or stabilizers; their release and environmental effects depend on the chemical and conditions."
    },
    {
        "category": "Plastic Pollution and Surface Detection",
        "question": "What is a single-use plastic?",
        "answer": "A single-use plastic is designed for one short use before disposal, such as some bags, wrappers, cups, and food containers."
    },
    {
        "category": "Plastic Pollution and Surface Detection",
        "question": "Why do plastic pellets appear on beaches?",
        "answer": "Industrial plastic pellets, sometimes called nurdles, can be lost during manufacturing or transport and then spread through waterways and shorelines."
    },
    {
        "category": "Plastic Pollution and Surface Detection",
        "question": "Can plastic debris transport organisms?",
        "answer": "Yes. Organisms can attach to floating debris and may be transported beyond their usual range, potentially contributing to species dispersal."
    },
    {
        "category": "Plastic Pollution and Surface Detection",
        "question": "What makes plastic cleanup at sea difficult?",
        "answer": "Debris is widely dispersed, moves with wind and currents, may be submerged, and can be mixed with wildlife or natural material; collection can also create ecological impacts."
    },
    {
        "category": "Plastic Pollution and Surface Detection",
        "question": "How should a visual plastic detection result be interpreted?",
        "answer": "It should be treated as a model prediction about visible image content, checked by a person, and not as a complete measurement of plastic pollution."
    },
    {
        "category": "Types of Marine Waste and Debris",
        "question": "What is marine debris?",
        "answer": "Marine debris is persistent solid material that has been manufactured or processed and is discarded, disposed of, or abandoned in the marine environment."
    },
    {
        "category": "Types of Marine Waste and Debris",
        "question": "What are common examples of land-based marine litter?",
        "answer": "Common examples include food wrappers, bottles, bags, cigarette filters, takeaway containers, and fragments carried by runoff or wind."
    },
    {
        "category": "Types of Marine Waste and Debris",
        "question": "What is derelict fishing gear?",
        "answer": "Derelict fishing gear is lost, abandoned, or discarded equipment such as nets, traps, lines, and ropes that remains in the environment."
    },
    {
        "category": "Types of Marine Waste and Debris",
        "question": "Why are synthetic ropes a marine hazard?",
        "answer": "Synthetic ropes can persist, entangle wildlife, and break into smaller fibres or fragments through abrasion and weathering."
    },
    {
        "category": "Types of Marine Waste and Debris",
        "question": "How can discarded fishing nets be identified visually?",
        "answer": "Nets may appear as mesh-like sheets or tangled strands, but visual appearance alone may not establish their material or origin."
    },
    {
        "category": "Types of Marine Waste and Debris",
        "question": "What risks can beverage bottles pose to marine animals?",
        "answer": "Bottles and their fragments can be ingested or cause entanglement, and they may persist and fragment if not recovered."
    },
    {
        "category": "Types of Marine Waste and Debris",
        "question": "Why is expanded polystyrene common in marine litter?",
        "answer": "Expanded polystyrene is lightweight and can break into small fragments, allowing pieces to disperse easily with wind and water."
    },
    {
        "category": "Types of Marine Waste and Debris",
        "question": "What are cigarette filters made from?",
        "answer": "Many cigarette filters contain cellulose acetate, a plastic-like material that can persist and release trapped chemicals when littered."
    },
    {
        "category": "Types of Marine Waste and Debris",
        "question": "Can glass be considered marine debris?",
        "answer": "Yes. Discarded glass is marine debris; it can create sharp hazards and may be difficult to distinguish from natural materials in some images."
    },
    {
        "category": "Types of Marine Waste and Debris",
        "question": "How can metal waste affect coastal environments?",
        "answer": "Metal debris can create physical hazards and may corrode or release substances depending on its composition and environmental conditions."
    },
    {
        "category": "Types of Marine Waste and Debris",
        "question": "What are textile fibres in marine pollution?",
        "answer": "Textile fibres are small strands released from fabrics through washing, wear, and disposal; many synthetic fibres are plastic-based."
    },
    {
        "category": "Types of Marine Waste and Debris",
        "question": "What is rubber debris in the ocean?",
        "answer": "Rubber debris includes discarded tyres, footwear, seals, and other rubber products that can persist and release particles as they wear."
    },
    {
        "category": "Types of Marine Waste and Debris",
        "question": "What is a ghost net?",
        "answer": "A ghost net is a fishing net that has been lost or abandoned and continues to drift or remain in place, potentially trapping marine organisms."
    },
    {
        "category": "Types of Marine Waste and Debris",
        "question": "Why are plastic straps and packaging bands hazardous?",
        "answer": "Straps and bands can tighten around animals or become tangled in habitats, causing injury or restricting movement."
    },
    {
        "category": "Types of Marine Waste and Debris",
        "question": "What is cargo-related marine debris?",
        "answer": "Cargo-related debris includes goods or packaging lost from ships and containers, which can disperse across large areas."
    },
    {
        "category": "Types of Marine Waste and Debris",
        "question": "How can discarded batteries threaten marine environments?",
        "answer": "Batteries may contain metals and electrolytes that can leak if damaged or corroded, so they require proper hazardous-waste handling."
    },
    {
        "category": "Types of Marine Waste and Debris",
        "question": "What is hazardous marine litter?",
        "answer": "Hazardous marine litter is debris that can cause chemical, biological, or physical harm, such as containers with residues, batteries, or sharp objects."
    },
    {
        "category": "Types of Marine Waste and Debris",
        "question": "Why can a model confuse natural objects with marine waste?",
        "answer": "Natural objects such as shells, rocks, seaweed, and animals can resemble debris in shape, colour, or texture, leading to classification errors."
    },
    {
        "category": "Types of Marine Waste and Debris",
        "question": "Can an underwater detector identify the exact material of an object?",
        "answer": "Not reliably unless the model was trained and validated for material identification; a class label may only indicate a broad visual category."
    },
    {
        "category": "Types of Marine Waste and Debris",
        "question": "Why should marine debris surveys record item categories?",
        "answer": "Consistent categories help compare observations, identify likely sources, and guide prevention, while documenting uncertainty improves data quality."
    },
    {
        "category": "Microplastics",
        "question": "What size range defines microplastics?",
        "answer": "Microplastics are commonly defined as plastic particles smaller than five millimetres; definitions of the lower size boundary vary across studies."
    },
    {
        "category": "Microplastics",
        "question": "What are primary microplastics?",
        "answer": "Primary microplastics are manufactured or released at small sizes, such as industrial pellets or particles from certain products. Secondary microplastics form when larger plastic items break into smaller pieces through weathering, sunlight, and abrasion."
    },
    {
        "category": "Microplastics",
        "question": "What are secondary microplastics?",
        "answer": "Secondary microplastics form when larger plastic objects fragment through weathering, sunlight, abrasion, and other environmental processes."
    },
    {
        "category": "Microplastics",
        "question": "What are nanoplastics?",
        "answer": "Nanoplastics are plastic particles smaller than microplastics, often discussed at nanometre scales, although measurement and definitions vary."
    },
    {
        "category": "Microplastics",
        "question": "Why are microplastics hard to monitor?",
        "answer": "They are small, diverse in shape and polymer type, and difficult to sample and identify consistently, especially at very small sizes."
    },
    {
        "category": "Microplastics",
        "question": "Can ordinary photographs reliably detect microplastics?",
        "answer": "Usually not. Many microplastics are below the resolution of ordinary cameras and require specialized sampling and analytical methods."
    },
    {
        "category": "Microplastics",
        "question": "How do synthetic clothes release microfibres?",
        "answer": "Fibres can detach during washing, wearing, and drying; wastewater treatment may capture some but not necessarily all particles."
    },
    {
        "category": "Microplastics",
        "question": "How can tyre wear contribute to microplastic pollution?",
        "answer": "Wear from vehicle tyres produces small particles that can be transported by road runoff into streams, estuaries, and coastal waters."
    },
    {
        "category": "Microplastics",
        "question": "Do wastewater treatment plants remove microplastics?",
        "answer": "Many treatment processes capture a substantial share of particles, but removal is not complete and captured particles may be transferred to sludge."
    },
    {
        "category": "Microplastics",
        "question": "How are microplastics collected for research?",
        "answer": "Researchers use carefully selected water, sediment, or organism sampling methods, with contamination controls and size-specific protocols."
    },
    {
        "category": "Microplastics",
        "question": "Why do researchers use contamination controls in microplastic studies?",
        "answer": "Airborne fibres and plastic equipment can contaminate samples, so blanks, clean handling, and documented procedures help prevent false measurements."
    },
    {
        "category": "Microplastics",
        "question": "How are plastic particles identified in laboratories?",
        "answer": "Methods can include microscopy for screening and spectroscopic techniques such as FTIR or Raman to identify polymer composition."
    },
    {
        "category": "Microplastics",
        "question": "Can microplastics enter marine food webs?",
        "answer": "Small organisms can ingest particles, and particles may move through feeding relationships, although transfer and effects vary by species and conditions."
    },
    {
        "category": "Microplastics",
        "question": "What is the difference between microplastic abundance and mass?",
        "answer": "Abundance counts particles, while mass measures their total weight; results can differ because particle sizes and shapes vary."
    },
    {
        "category": "Microplastics",
        "question": "Why does microplastic sampling mesh size matter?",
        "answer": "Mesh size determines which particles are retained, so different mesh sizes can produce different measured abundances and limit direct comparisons."
    },
    {
        "category": "Microplastics",
        "question": "Can microplastics carry chemicals?",
        "answer": "Plastic particles can contain additives and may adsorb some environmental chemicals, but the importance of this pathway depends on the particle and exposure conditions."
    },
    {
        "category": "Microplastics",
        "question": "Are all tiny particles found in seawater plastic?",
        "answer": "No. Natural fibres, minerals, biological fragments, and other materials can resemble plastic, so identification requires appropriate verification."
    },
    {
        "category": "Microplastics",
        "question": "Why is comparing microplastic studies difficult?",
        "answer": "Studies may use different sampling locations, size cut-offs, lab methods, contamination controls, and reporting units."
    },
    {
        "category": "Microplastics",
        "question": "What prevention steps can reduce microfibre release?",
        "answer": "Options include durable fabrics, careful laundry practices, effective filtration where suitable, improved textile design, and wastewater controls."
    },
    {
        "category": "Microplastics",
        "question": "Can OceanEye AI quantify microplastics?",
        "answer": "No. Its visible-object detector is not a validated microplastic measurement tool; microplastics generally require specialized sampling and laboratory analysis."
    },
    {
        "category": "Marine Ecosystems and Wildlife",
        "question": "What is a marine ecosystem?",
        "answer": "A marine ecosystem is a community of organisms interacting with one another and with physical conditions in saltwater environments."
    },
    {
        "category": "Marine Ecosystems and Wildlife",
        "question": "Why are coral reefs ecologically important?",
        "answer": "Coral reefs provide habitat, support biodiversity, help protect some coastlines, and sustain fisheries and tourism in many regions."
    },
    {
        "category": "Marine Ecosystems and Wildlife",
        "question": "How can plastic debris damage coral reefs?",
        "answer": "Debris can abrade, shade, or physically damage coral structures and may carry pathogens or other organisms."
    },
    {
        "category": "Marine Ecosystems and Wildlife",
        "question": "Why are mangrove forests important?",
        "answer": "Mangroves provide nursery habitat, store carbon, trap sediment, support biodiversity, and help reduce some coastal erosion and storm impacts."
    },
    {
        "category": "Marine Ecosystems and Wildlife",
        "question": "How do seagrass meadows support marine life?",
        "answer": "Seagrass provides feeding and nursery habitat, stabilizes sediments, stores carbon, and supports diverse marine communities."
    },
    {
        "category": "Marine Ecosystems and Wildlife",
        "question": "How can marine litter affect sea turtles?",
        "answer": "Turtles may ingest plastic mistaken for prey or become entangled in discarded fishing gear and other debris."
    },
    {
        "category": "Marine Ecosystems and Wildlife",
        "question": "Why are seabirds vulnerable to plastic pollution?",
        "answer": "Seabirds may mistake floating plastic for food, ingest it, or become entangled in lines and packaging."
    },
    {
        "category": "Marine Ecosystems and Wildlife",
        "question": "How can marine mammals be affected by lost fishing gear?",
        "answer": "Whales, dolphins, seals, and other mammals can become entangled, which may restrict movement, cause wounds, or impair feeding."
    },
    {
        "category": "Marine Ecosystems and Wildlife",
        "question": "What is bycatch?",
        "answer": "Bycatch is the unintended capture of non-target species during fishing; lost or abandoned gear can continue causing unintended capture."
    },
    {
        "category": "Marine Ecosystems and Wildlife",
        "question": "How does pollution affect plankton?",
        "answer": "Certain contaminants, nutrient changes, and plastic particles can affect plankton communities, which form the base of many marine food webs."
    },
    {
        "category": "Marine Ecosystems and Wildlife",
        "question": "What is a benthic organism?",
        "answer": "A benthic organism lives on, in, or near the bottom of a water body, including seafloor animals and many sediment-dwelling species."
    },
    {
        "category": "Marine Ecosystems and Wildlife",
        "question": "Why can seafloor debris be difficult to remove?",
        "answer": "Debris may be buried, entangled with habitats, or located in deep or sensitive areas where recovery could cause additional disturbance."
    },
    {
        "category": "Marine Ecosystems and Wildlife",
        "question": "What is bioaccumulation?",
        "answer": "Bioaccumulation is the build-up of a substance in an organism over time when uptake exceeds elimination."
    },
    {
        "category": "Marine Ecosystems and Wildlife",
        "question": "What is biomagnification?",
        "answer": "Biomagnification is an increase in the concentration of certain substances in organisms at higher trophic levels of a food web."
    },
    {
        "category": "Marine Ecosystems and Wildlife",
        "question": "How can ocean warming affect species distribution?",
        "answer": "Warming can shift suitable habitat ranges, alter seasonal patterns, and increase stress for species near their thermal limits."
    },
    {
        "category": "Marine Ecosystems and Wildlife",
        "question": "Why are polar marine ecosystems sensitive to environmental change?",
        "answer": "Many polar species are adapted to cold conditions and seasonal ice, so warming and ice loss can change habitat and food availability."
    },
    {
        "category": "Marine Ecosystems and Wildlife",
        "question": "How does ocean acidification affect shell-forming organisms?",
        "answer": "Lower carbonate availability can make it more difficult for some organisms to build or maintain calcium carbonate shells and skeletons."
    },
    {
        "category": "Marine Ecosystems and Wildlife",
        "question": "What is habitat degradation?",
        "answer": "Habitat degradation is a decline in the quality or function of a habitat due to pressures such as pollution, physical disturbance, or climate change."
    },
    {
        "category": "Marine Ecosystems and Wildlife",
        "question": "Why is biodiversity important in marine environments?",
        "answer": "Biodiversity supports ecosystem functions, resilience, food webs, and the range of ecological services that marine systems provide."
    },
    {
        "category": "Marine Ecosystems and Wildlife",
        "question": "Can a visual trash detector measure harm to wildlife?",
        "answer": "No. It can flag visible objects in images, but assessing wildlife harm requires biological observations and appropriate ecological evidence."
    },
    {
        "category": "Ocean Currents and Geographical Distribution",
        "question": "What is an ocean current?",
        "answer": "An ocean current is a persistent or recurring movement of seawater driven by factors such as wind, density differences, tides, and Earth's rotation."
    },
    {
        "category": "Ocean Currents and Geographical Distribution",
        "question": "How can currents move floating marine debris?",
        "answer": "Currents transport floating material across coastal and open-ocean regions, while winds and waves also influence its direction and speed."
    },
    {
        "category": "Ocean Currents and Geographical Distribution",
        "question": "What are subtropical ocean gyres?",
        "answer": "Subtropical gyres are large systems of circulating surface currents that can concentrate floating material in convergence regions."
    },
    {
        "category": "Ocean Currents and Geographical Distribution",
        "question": "Why can floating debris accumulate in convergence zones?",
        "answer": "Surface currents and winds can bring floating material together in areas where water movement converges."
    },
    {
        "category": "Ocean Currents and Geographical Distribution",
        "question": "Do ocean gyres contain only plastic waste?",
        "answer": "No. Gyres contain seawater, plankton, natural material, and dispersed debris; plastic is one component and is not necessarily a continuous visible island."
    },
    {
        "category": "Ocean Currents and Geographical Distribution",
        "question": "How do rivers influence coastal litter patterns?",
        "answer": "Rivers can deliver land-based debris to estuaries and coastal waters, with loads changing according to rainfall, land use, and waste management."
    },
    {
        "category": "Ocean Currents and Geographical Distribution",
        "question": "Why are river mouths important monitoring locations?",
        "answer": "River mouths are potential entry points for land-based litter and pollutants, making them useful locations for targeted monitoring."
    },
    {
        "category": "Ocean Currents and Geographical Distribution",
        "question": "How do tides affect shoreline debris?",
        "answer": "Tides can move debris between beaches, tidal flats, estuaries, and nearshore waters, changing where material is deposited or exposed."
    },
    {
        "category": "Ocean Currents and Geographical Distribution",
        "question": "What role does wind play in floating litter movement?",
        "answer": "Wind can push floating objects at the surface and move lightweight debris along coastlines or offshore, depending on object shape and conditions."
    },
    {
        "category": "Ocean Currents and Geographical Distribution",
        "question": "How can bathymetry influence marine debris distribution?",
        "answer": "Seafloor depth and shape can affect currents and sediment transport, influencing where some debris settles or accumulates."
    },
    {
        "category": "Ocean Currents and Geographical Distribution",
        "question": "What is a marine pollution hotspot?",
        "answer": "A hotspot is an area with relatively elevated pollution observations or risk under a defined method; it should be supported by comparable data."
    },
    {
        "category": "Ocean Currents and Geographical Distribution",
        "question": "Why should hotspot maps show sampling effort?",
        "answer": "Areas with more surveys may show more detections simply because they were observed more often, so effort information helps interpret apparent hotspots."
    },
    {
        "category": "Ocean Currents and Geographical Distribution",
        "question": "What is geographic information system mapping?",
        "answer": "A geographic information system, or GIS, stores, manages, analyses, and displays data linked to geographic locations."
    },
    {
        "category": "Ocean Currents and Geographical Distribution",
        "question": "Why are GPS coordinates useful in marine surveys?",
        "answer": "Coordinates allow observations to be placed geographically, revisited, compared, and combined with other spatial information."
    },
    {
        "category": "Ocean Currents and Geographical Distribution",
        "question": "What is geotagging an image?",
        "answer": "Geotagging attaches geographic coordinates and sometimes time information to an image, often using GPS metadata."
    },
    {
        "category": "Ocean Currents and Geographical Distribution",
        "question": "Can image metadata always provide a reliable location?",
        "answer": "No. Metadata may be missing, inaccurate, altered, or refer to a device location rather than the exact observation point."
    },
    {
        "category": "Ocean Currents and Geographical Distribution",
        "question": "Why should a map distinguish observed sites from estimated areas?",
        "answer": "Separating actual observation locations from interpolated or estimated areas prevents viewers from mistaking predictions for direct measurements."
    },
    {
        "category": "Ocean Currents and Geographical Distribution",
        "question": "How can seasonal changes affect debris distribution?",
        "answer": "Monsoons, storms, seasonal winds, river flows, and currents can change debris transport and deposition over time."
    },
    {
        "category": "Ocean Currents and Geographical Distribution",
        "question": "What is spatial sampling bias?",
        "answer": "Spatial sampling bias occurs when observations are concentrated in some places while other areas are under-sampled, limiting geographic conclusions."
    },
    {
        "category": "Ocean Currents and Geographical Distribution",
        "question": "Can OceanEye AI infer a location from an image alone?",
        "answer": "No. A location should come from user input or trustworthy metadata; the application should not invent coordinates from visual appearance."
    },
    {
        "category": "AI and Computer Vision",
        "question": "What is computer vision?",
        "answer": "Computer vision is a field of AI that enables computers to interpret information from images and videos, such as objects, patterns, and scenes."
    },
    {
        "category": "AI and Computer Vision",
        "question": "What is object detection?",
        "answer": "Object detection identifies object categories and estimates their locations in an image, commonly using bounding boxes and confidence scores."
    },
    {
        "category": "AI and Computer Vision",
        "question": "How is object detection different from image classification?",
        "answer": "Image classification assigns labels to an entire image, while object detection can identify and locate multiple objects within the image."
    },
    {
        "category": "AI and Computer Vision",
        "question": "What is a bounding box?",
        "answer": "A bounding box is a rectangle around a predicted object, usually represented by its corner coordinates or centre, width, and height."
    },
    {
        "category": "AI and Computer Vision",
        "question": "What does a class label mean in an object detector?",
        "answer": "A class label is the category the model predicts for a detected region, such as trash, fish, or another class represented in its training data."
    },
    {
        "category": "AI and Computer Vision",
        "question": "What is YOLO in computer vision?",
        "answer": "YOLO means You Only Look Once; it is a family of object-detection models that predicts object classes and locations in a single model pass."
    },
    {
        "category": "AI and Computer Vision",
        "question": "What is transfer learning?",
        "answer": "Transfer learning reuses knowledge from a model trained on one dataset or task and adapts it to another task, often reducing training requirements."
    },
    {
        "category": "AI and Computer Vision",
        "question": "Why does training data quality matter?",
        "answer": "Models learn patterns from their training data, so inaccurate labels, limited diversity, or poor image quality can lead to unreliable predictions."
    },
    {
        "category": "AI and Computer Vision",
        "question": "What is a validation dataset?",
        "answer": "A validation dataset is used during model development to assess performance and guide choices without using the final test set for tuning."
    },
    {
        "category": "AI and Computer Vision",
        "question": "Why should a test dataset be kept separate?",
        "answer": "A separate test set provides a less biased estimate of performance on unseen examples after model development decisions are complete."
    },
    {
        "category": "AI and Computer Vision",
        "question": "What is overfitting in machine learning?",
        "answer": "Overfitting occurs when a model learns training-specific patterns too closely and performs poorly on new data."
    },
    {
        "category": "AI and Computer Vision",
        "question": "What is class imbalance?",
        "answer": "Class imbalance occurs when some categories have many more training examples than others, which can make performance uneven across classes."
    },
    {
        "category": "AI and Computer Vision",
        "question": "What is non-maximum suppression?",
        "answer": "Non-maximum suppression removes overlapping duplicate predictions by keeping selected high-scoring boxes according to an overlap rule."
    },
    {
        "category": "AI and Computer Vision",
        "question": "What is intersection over union?",
        "answer": "Intersection over Union, or IoU, measures overlap between two boxes by dividing their intersection area by their union area."
    },
    {
        "category": "AI and Computer Vision",
        "question": "What is a confidence threshold in object detection?",
        "answer": "A confidence threshold is a cutoff used to filter predictions; raising it usually reduces the number of displayed detections but may also remove true objects."
    },
    {
        "category": "AI and Computer Vision",
        "question": "Does a high confidence score prove a detection is correct?",
        "answer": "No. Confidence is a model score, not a guarantee of correctness or a direct measure of scientific accuracy."
    },
    {
        "category": "AI and Computer Vision",
        "question": "What is domain shift in computer vision?",
        "answer": "Domain shift occurs when deployment images differ from training data, for example in lighting, camera type, water clarity, or background conditions."
    },
    {
        "category": "AI and Computer Vision",
        "question": "What is model explainability?",
        "answer": "Model explainability presents information that helps people inspect predictions, such as labels, confidence values, and bounding boxes, without necessarily revealing internal reasoning."
    },
    {
        "category": "AI and Computer Vision",
        "question": "Why do object detectors produce false positives?",
        "answer": "False positives can occur when backgrounds, natural objects, reflections, or visual patterns resemble learned features of a target class."
    },
    {
        "category": "AI and Computer Vision",
        "question": "Why can an object detector miss real debris?",
        "answer": "A detector may miss objects that are small, blurred, occluded, low contrast, outside its training distribution, or filtered by the confidence threshold."
    },
    {
        "category": "Image, Video, Drone and Satellite Monitoring",
        "question": "Why does image resolution matter for marine trash detection?",
        "answer": "Higher resolution can preserve details of small objects, but useful detection also depends on focus, contrast, lighting, and the model's training."
    },
    {
        "category": "Image, Video, Drone and Satellite Monitoring",
        "question": "How can underwater turbidity affect detection?",
        "answer": "Turbidity scatters light and reduces visibility and contrast, making objects harder for cameras and detection models to distinguish."
    },
    {
        "category": "Image, Video, Drone and Satellite Monitoring",
        "question": "Why is underwater lighting challenging?",
        "answer": "Light changes with depth, water clarity, angle, and artificial illumination, which can alter object colours and create shadows or glare."
    },
    {
        "category": "Image, Video, Drone and Satellite Monitoring",
        "question": "What is an ROV used for in marine monitoring?",
        "answer": "A remotely operated vehicle is an underwater platform controlled from a surface vessel and can carry cameras and sensors to inspect habitats and debris."
    },
    {
        "category": "Image, Video, Drone and Satellite Monitoring",
        "question": "How can autonomous underwater vehicles support surveys?",
        "answer": "Autonomous underwater vehicles can follow planned routes and collect imagery or sensor data over areas that may be difficult to inspect manually."
    },
    {
        "category": "Image, Video, Drone and Satellite Monitoring",
        "question": "What can aerial drones contribute to coastal litter surveys?",
        "answer": "Drones can capture georeferenced images of beaches and shallow coastal areas, helping survey visible debris over larger areas than ground inspection alone."
    },
    {
        "category": "Image, Video, Drone and Satellite Monitoring",
        "question": "What are limitations of satellite-based marine litter monitoring?",
        "answer": "Satellites may detect only sufficiently large or dense surface features under suitable conditions; small, submerged, dispersed, or cloud-obscured debris is difficult to observe."
    },
    {
        "category": "Image, Video, Drone and Satellite Monitoring",
        "question": "Why should drone images include scale information?",
        "answer": "A known scale or suitable ground reference helps estimate object size and supports more consistent comparisons across images."
    },
    {
        "category": "Image, Video, Drone and Satellite Monitoring",
        "question": "How does motion blur affect video detection?",
        "answer": "Motion blur removes edge detail and can make objects less distinct, potentially reducing detection accuracy or causing missed predictions."
    },
    {
        "category": "Image, Video, Drone and Satellite Monitoring",
        "question": "What is frame sampling in video analysis?",
        "answer": "Frame sampling processes selected frames at a chosen interval instead of every frame, reducing computation while potentially missing brief events."
    },
    {
        "category": "Image, Video, Drone and Satellite Monitoring",
        "question": "What is object tracking across video frames?",
        "answer": "Object tracking links detections across successive frames to estimate which observations belong to the same moving object."
    },
    {
        "category": "Image, Video, Drone and Satellite Monitoring",
        "question": "How does ByteTrack support video analysis?",
        "answer": "ByteTrack associates detections across frames using motion and detection information to maintain track IDs, but IDs can be lost or reassigned."
    },
    {
        "category": "Image, Video, Drone and Satellite Monitoring",
        "question": "Why can tracking IDs change during a video?",
        "answer": "An object may disappear, become occluded, move rapidly, or look different between frames, causing a tracker to lose and later reassign its identity."
    },
    {
        "category": "Image, Video, Drone and Satellite Monitoring",
        "question": "Why are frame detections different from unique object counts?",
        "answer": "The same physical object may be detected in many frames, so summing frame detections counts repeated observations rather than distinct objects."
    },
    {
        "category": "Image, Video, Drone and Satellite Monitoring",
        "question": "How can occlusion affect marine video tracking?",
        "answer": "When debris is hidden by waves, animals, vegetation, or other objects, a tracker may temporarily lose the object or connect it to the wrong track."
    },
    {
        "category": "Image, Video, Drone and Satellite Monitoring",
        "question": "Why should original and annotated videos both be retained?",
        "answer": "The original preserves the source evidence, while the annotated version makes model predictions easier to inspect and compare."
    },
    {
        "category": "Image, Video, Drone and Satellite Monitoring",
        "question": "What is georeferenced video?",
        "answer": "Georeferenced video includes synchronized location information so observations can be associated with geographic positions along a recorded route."
    },
    {
        "category": "Image, Video, Drone and Satellite Monitoring",
        "question": "How can camera angle affect debris visibility?",
        "answer": "Camera angle changes apparent object shape, size, overlap, and contrast, which can influence both human interpretation and model predictions."
    },
    {
        "category": "Image, Video, Drone and Satellite Monitoring",
        "question": "Why should underwater cameras be calibrated?",
        "answer": "Calibration helps characterize lens distortion and image geometry, improving measurement consistency when camera-based measurements are required."
    },
    {
        "category": "Image, Video, Drone and Satellite Monitoring",
        "question": "Can a single video establish total pollution in a site?",
        "answer": "No. A video samples a limited view and time period; representative surveys and validated methods are needed for broader environmental estimates."
    },
    {
        "category": "Pollution Analytics and Scientific Evaluation",
        "question": "What is detection count in an image analysis?",
        "answer": "Detection count is the number of predictions returned for the analysed image at the selected model settings; it is not automatically a count of verified objects."
    },
    {
        "category": "Pollution Analytics and Scientific Evaluation",
        "question": "Why should image and video counts be reported separately?",
        "answer": "Image counts usually describe one image, while video counts may include repeated frame-level observations and tracking estimates, so they are not directly interchangeable."
    },
    {
        "category": "Pollution Analytics and Scientific Evaluation",
        "question": "What is a unique-object estimate in video analytics?",
        "answer": "It is an estimate of distinct tracked objects after linking detections across frames; tracking errors can cause under-counting or over-counting."
    },
    {
        "category": "Pollution Analytics and Scientific Evaluation",
        "question": "Why should detection rates be normalized by survey effort?",
        "answer": "Rates per frame, minute, area, or distance can make observations more comparable when surveys differ in duration or coverage."
    },
    {
        "category": "Pollution Analytics and Scientific Evaluation",
        "question": "What is ground truth in model evaluation?",
        "answer": "Ground truth is a trusted reference annotation created or verified by people using a defined labelling protocol."
    },
    {
        "category": "Pollution Analytics and Scientific Evaluation",
        "question": "What is accuracy?",
        "answer": "Accuracy is the proportion of all evaluated samples classified correctly, calculated as (true positives plus true negatives) divided by all samples."
    },
    {
        "category": "Pollution Analytics and Scientific Evaluation",
        "question": "What is precision?",
        "answer": "Precision is the proportion of predicted positive cases that are truly positive: TP divided by TP plus FP."
    },
    {
        "category": "Pollution Analytics and Scientific Evaluation",
        "question": "What is recall?",
        "answer": "Recall is the proportion of actual positive cases correctly identified: TP divided by TP plus FN."
    },
    {
        "category": "Pollution Analytics and Scientific Evaluation",
        "question": "What does the F1-score summarize?",
        "answer": "The F1-score is the harmonic mean of precision and recall and balances those two measures."
    },
    {
        "category": "Pollution Analytics and Scientific Evaluation",
        "question": "What is specificity?",
        "answer": "Specificity is the proportion of actual negative cases correctly identified: TN divided by TN plus FP."
    },
    {
        "category": "Pollution Analytics and Scientific Evaluation",
        "question": "What does a confusion matrix show?",
        "answer": "A confusion matrix summarizes true positives, true negatives, false positives, and false negatives for a labelled evaluation set."
    },
    {
        "category": "Pollution Analytics and Scientific Evaluation",
        "question": "What is mean Average Precision for object detection?",
        "answer": "Mean Average Precision averages precision-recall performance across classes at specified IoU criteria and requires ground-truth bounding boxes."
    },
    {
        "category": "Pollution Analytics and Scientific Evaluation",
        "question": "Why is IoU used in object detection evaluation?",
        "answer": "IoU quantifies how closely a predicted box overlaps a reference box and is used to decide whether a localization prediction matches ground truth."
    },
    {
        "category": "Pollution Analytics and Scientific Evaluation",
        "question": "Why is a small evaluation dataset risky?",
        "answer": "A small dataset may not represent varied conditions and can produce unstable metrics that change substantially with a few samples."
    },
    {
        "category": "Pollution Analytics and Scientific Evaluation",
        "question": "What is inter-annotator agreement?",
        "answer": "Inter-annotator agreement measures how consistently different people label the same data, helping assess ambiguity and annotation quality."
    },
    {
        "category": "Pollution Analytics and Scientific Evaluation",
        "question": "What is calibration of a confidence score?",
        "answer": "Calibration checks whether predictions assigned a given confidence level are correct at approximately that frequency on an appropriate evaluation set."
    },
    {
        "category": "Pollution Analytics and Scientific Evaluation",
        "question": "Why should evaluation data represent deployment conditions?",
        "answer": "Performance measured on similar cameras, water conditions, locations, and object types is more informative about how the model may behave in actual use."
    },
    {
        "category": "Pollution Analytics and Scientific Evaluation",
        "question": "What is a baseline model in an evaluation study?",
        "answer": "A baseline is a simple or existing reference method used to judge whether a more complex approach provides meaningful improvement."
    },
    {
        "category": "Pollution Analytics and Scientific Evaluation",
        "question": "Why must pollution screening levels be labelled as heuristic?",
        "answer": "A count-based screening category is a simplified indicator and does not account for area, volume, sampling effort, object mass, or ecological impact."
    },
    {
        "category": "Pollution Analytics and Scientific Evaluation",
        "question": "How should uncertainty be reported in pollution analytics?",
        "answer": "Reports should state data sources, sampling limits, model settings, possible errors, and uncertainty rather than presenting estimates as exact environmental measurements."
    },
    {
        "category": "Prevention, Management and OceanEye AI",
        "question": "What everyday actions can reduce marine litter?",
        "answer": "Use reusable items, avoid unnecessary packaging, dispose of waste correctly, secure litter, and support local waste reduction and cleanup initiatives."
    },
    {
        "category": "Prevention, Management and OceanEye AI",
        "question": "Why is better waste collection important near coasts?",
        "answer": "Reliable collection and disposal reduce the chance that litter is blown, washed, or dumped into waterways and the sea."
    },
    {
        "category": "Prevention, Management and OceanEye AI",
        "question": "What is extended producer responsibility?",
        "answer": "Extended producer responsibility is a policy approach that makes producers responsible for aspects of product collection, recycling, or end-of-life management."
    },
    {
        "category": "Prevention, Management and OceanEye AI",
        "question": "How can ports help prevent marine pollution?",
        "answer": "Ports can provide waste reception facilities, enforce waste-handling procedures, and support reporting and recovery of lost fishing or cargo materials."
    },
    {
        "category": "Prevention, Management and OceanEye AI",
        "question": "What is a marine protected area?",
        "answer": "A marine protected area is a defined marine space managed for long-term conservation of nature and associated ecosystem services."
    },
    {
        "category": "Prevention, Management and OceanEye AI",
        "question": "Why are beach cleanups not a substitute for waste prevention?",
        "answer": "Cleanups remove some existing litter, but prevention reduces the continuing flow of new waste and is needed for lasting improvement."
    },
    {
        "category": "Prevention, Management and OceanEye AI",
        "question": "How can citizen science support marine litter research?",
        "answer": "Volunteers can collect observations using standardized protocols, providing useful coverage when data quality, training, and validation are managed."
    },
    {
        "category": "Prevention, Management and OceanEye AI",
        "question": "Why should cleanup data use consistent item categories?",
        "answer": "Consistent categories make results easier to compare across sites and dates and can help identify recurring litter sources."
    },
    {
        "category": "Prevention, Management and OceanEye AI",
        "question": "How can schools teach responsible ocean stewardship?",
        "answer": "Schools can combine marine science lessons with waste audits, reusable practices, local waterway projects, and evidence-based conservation activities."
    },
    {
        "category": "Prevention, Management and OceanEye AI",
        "question": "What is circular economy thinking for plastics?",
        "answer": "A circular economy aims to reduce material use, design products for durability and reuse, and keep materials in useful circulation while minimizing waste."
    },
    {
        "category": "Prevention, Management and OceanEye AI",
        "question": "What is the purpose of OceanEye AI?",
        "answer": "OceanEye AI is an academic prototype that uses a FathomNet marine-object detector to explore visual identification of predicted marine trash in uploaded images and videos."
    },
    {
        "category": "Prevention, Management and OceanEye AI",
        "question": "Which detection model does OceanEye AI use?",
        "answer": "The project configuration uses the FathomNet Trash Detector based on YOLOv8x, downloaded from the FathomNet Hugging Face repository."
    },
    {
        "category": "Prevention, Management and OceanEye AI",
        "question": "What input formats does OceanEye AI support?",
        "answer": "The current application supports common image formats such as JPG, JPEG, and PNG, and video formats such as MP4, AVI, and MOV, subject to the deployed codec support."
    },
    {
        "category": "Prevention, Management and OceanEye AI",
        "question": "What does the OceanEye confidence slider control?",
        "answer": "The slider sets the minimum confidence threshold used to display model predictions; changing it can alter the number of detections shown."
    },
    {
        "category": "Prevention, Management and OceanEye AI",
        "question": "What does OceanEye's pollution screening indicator mean?",
        "answer": "It is a heuristic category derived from the application's detection counts, not a scientific measurement of pollution concentration or environmental condition."
    },
    {
        "category": "Prevention, Management and OceanEye AI",
        "question": "How does OceanEye AI store analysis history?",
        "answer": "The application records analysis summaries and selected report data in a local SQLite database; persistence depends on the hosting environment and its storage configuration."
    },
    {
        "category": "Prevention, Management and OceanEye AI",
        "question": "What does OceanEye's geographical mapping feature require?",
        "answer": "It requires coordinates or location information supplied by the user or available from image metadata; the application should not invent observation locations."
    },
    {
        "category": "Prevention, Management and OceanEye AI",
        "question": "What does OceanEye's explainability page show?",
        "answer": "It presents visible model outputs such as predicted classes, confidence values, annotated images, and bounding-box details, but does not reveal the model's internal reasoning."
    },
    {
        "category": "Prevention, Management and OceanEye AI",
        "question": "What can OceanEye's scientific evaluation page measure?",
        "answer": "It can calculate binary-label metrics such as accuracy, precision, recall, F1-score, specificity, and a confusion matrix from user-supplied ground-truth labels and predictions."
    },
    {
        "category": "Prevention, Management and OceanEye AI",
        "question": "What are the main limitations of OceanEye AI?",
        "answer": "Results depend on image quality, model coverage, confidence settings, tracking reliability, and user-supplied data; predictions need human review and are not verified pollution measurements."
    }
]

_SYNONYMS = {
    "garbage": "litter trash waste debris",
    "rubbish": "litter trash waste debris",
    "litter": "trash waste debris garbage",
    "debris": "trash waste litter garbage",
    "waste": "trash litter debris garbage",
    "trash": "litter waste debris garbage",
    "sea": "ocean marine seawater",
    "seas": "ocean marine",
    "ocean": "sea marine seawater",
    "marine": "ocean sea",
    "seawater": "ocean sea water",
    "plastic": "plastics polymer",
    "plastics": "plastic polymer",
    "microplastic": "microplastics tiny plastic particles",
    "microplastics": "microplastic tiny plastic particles",
    "picture": "image photo photograph",
    "photo": "image picture photograph",
    "photograph": "image photo picture",
    "image": "photo picture photograph",
    "clip": "video footage",
    "footage": "video clip",
    "video": "footage clip frames",
    "gps": "coordinates location geotag",
    "coordinates": "gps location latitude longitude",
    "location": "coordinates gps place",
    "garbage detection": "trash detection litter identification",
    "pollution": "contamination waste litter",
    "tiny": "micro small miniature",
    "bits": "particles fragments pieces",
    "piece": "pieces fragment object",
    "pieces": "piece fragments objects",
    "particle": "particles microplastic",
    "particles": "particle microplastics",
    "spot": "detect identify recognize find",
    "find": "detect identify locate",
    "cutoff": "threshold minimum limit",
    "threshold": "cutoff minimum limit",
    "score": "confidence probability",
    "checked": "evaluated assessed tested",
    "check": "evaluate assess test",
    "verified": "groundtruth confirmed labelled",
    "labels": "annotations categories groundtruth",
    "label": "annotation category groundtruth",
    "stop": "reduce prevent avoid",
    "prevent": "reduce stop avoid",
    "reduce": "prevent stop minimize",
    "reach": "enter travel flow get",
    "get": "reach enter flow",
    "every": "all each",
    "wildlife": "animals fauna species",
    "animals": "wildlife species fauna",
    "ai": "artificial intelligence machine learning",
    "artificial": "ai machine intelligence",
    "detector": "model object detection classifier",
    "detection": "identify recognize object detection",
    "identify": "detect recognize classify",
    "recognize": "identify detect classify",
    "accuracy": "correctness performance metric",
    "precision": "positive predictive value",
    "recall": "sensitivity true positive rate",
    "tracking": "track identity bytetrack",
    "current": "ocean flow circulation",
    "currents": "ocean flow circulation",
    "gyre": "ocean current convergence",
    "gyres": "ocean currents convergence",
}



_INTENT_ALIASES = {
    "garbage get into the sea": "How does plastic waste reach the ocean?",
    "garbage get into sea": "How does plastic waste reach the ocean?",
    "trash enter the ocean": "How does plastic waste reach the ocean?",
    "litter reach the sea": "How does plastic waste reach the ocean?",
    "tiny plastic bits": "What size range defines microplastics?",
    "tiny plastic pieces": "What size range defines microplastics?",
    "small plastic particles": "What size range defines microplastics?",
    "photo spot every piece of plastic": "Can surface images detect all marine plastic pollution?",
    "camera detect all plastic": "Can surface images detect all marine plastic pollution?",
    "image detect plastic waste": "Can surface images detect all marine plastic pollution?",
    "confidence cutoff": "What is a confidence threshold in object detection?",
    "minimum confidence": "What is a confidence threshold in object detection?",
    "confidence slider": "What is a confidence threshold in object detection?",
    "checked against verified labels": "What is ground truth in model evaluation?",
    "compare with ground truth": "What is ground truth in model evaluation?",
    "model checked against labels": "What is ground truth in model evaluation?",
    "stop plastic litter": "What is source reduction in plastic management?",
    "reduce plastic trash": "What is source reduction in plastic management?",
    "prevent plastic waste": "What is source reduction in plastic management?",
    "ocean flows move floating rubbish": "How can currents move floating marine debris?",
    "goal of oceaneye": "What is the purpose of OceanEye AI?",
    "tracking ids change in a clip": "Why can tracking IDs change during a video?",
    "oil pollution in the sea": "How does oil pollution affect seawater?",
    "oil pollution in sea": "How does oil pollution affect seawater?",
    "what causes oil pollution": "How does oil pollution affect seawater?",
    "trash harm turtles": "How can marine litter affect sea turtles?",
    "plastic harm turtles": "How can marine litter affect sea turtles?",
    "how does trash affect turtles": "How can marine litter affect sea turtles?",
    "difference between primary and secondary microplastics": "What are primary microplastics?",
    "what is a false negative": "What does a confusion matrix show?",
    "false negative in object detection": "What does a confusion matrix show?",
    "add gps location to an analysis": "What does OceanEye's geographical mapping feature require?",
    "add gps location": "What does OceanEye's geographical mapping feature require?",
    "pollution be measured scientifically": "How do scientists monitor marine water quality?",
    "measure pollution scientifically": "How do scientists monitor marine water quality?",
    "what is an ocean gyre": "What are subtropical ocean gyres?",
    "camera detect rubbish underwater": "Can surface images detect all marine plastic pollution?",
    "plastic waste difficult to clean up": "What makes plastic cleanup at sea difficult?",
    "what is a map hotspot": "What is a marine pollution hotspot?",
    "what is marine litter": "What is marine debris?",
    "what are microplastics": "What size range defines microplastics?",
    "what is a microplastic": "What size range defines microplastics?",
    "water clarity matter for image recognition": "How can underwater turbidity affect detection?",
}


_STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "being", "been",
    "what", "which", "who", "where", "when", "why", "how", "does", "do",
    "did", "can", "could", "would", "should", "will", "to", "of", "in",
    "on", "for", "from", "by", "with", "and", "or", "it", "its", "this",
    "that", "these", "those", "my", "your", "we", "our", "about", "into",
    "than", "then", "as", "at", "become", "help", "use", "used",
    "get", "into", "every", "all", "each", "piece", "pieces", "me",
    "please", "tell", "explain", "show", "much", "many"
}


def normalize_text(value):
    value = str(value or "").lower()
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return " ".join(value.split())


def _tokens(value):
    return {
        token for token in normalize_text(value).split()
        if token not in _STOP_WORDS and len(token) > 1
    }


def _expanded_tokens(value):
    tokens = _tokens(value)
    expanded = set(tokens)
    for token in list(tokens):
        for synonym in _SYNONYMS.get(token, "").split():
            expanded.add(synonym)
    return expanded


def get_question_bank():
    """Return an ordered category-to-question-list mapping."""
    bank = {}
    for item in KNOWLEDGE_ENTRIES:
        bank.setdefault(item["category"], []).append(item["question"])
    return bank


def search_questions(query="", category=None):
    """Search canonical questions and paraphrase-friendly terms."""
    query_norm = normalize_text(query)
    query_tokens = _expanded_tokens(query)
    results = []

    for item in KNOWLEDGE_ENTRIES:
        if category and item["category"] != category:
            continue

        question_norm = normalize_text(item["question"])
        question_tokens = _expanded_tokens(item["question"])

        if not query_norm:
            results.append(item["question"])
            continue

        if query_norm in question_norm or question_norm in query_norm:
            results.append(item["question"])
            continue

        overlap = len(query_tokens & question_tokens)
        denominator = max(1, len(query_tokens))
        if overlap / denominator >= 0.45:
            results.append(item["question"])

    return results


def find_best_answer(question, minimum_score=0.34):
    """Return the best supported answer, or None if no good match exists."""
    query_norm = normalize_text(question)
    query_tokens = _tokens(question)

    if not query_tokens:
        return None

    question_lookup = {
        normalize_text(item["question"]): item
        for item in KNOWLEDGE_ENTRIES
    }

    exact_item = question_lookup.get(query_norm)
    if exact_item:
        return {
            "question": exact_item["question"],
            "category": exact_item["category"],
            "answer": exact_item["answer"],
            "match_score": 1.0
        }

    # Explicit paraphrases take priority over fuzzy matching.
    for alias, canonical in _INTENT_ALIASES.items():
        if alias in query_norm:
            item = question_lookup.get(normalize_text(canonical))
            if item:
                return {
                    "question": item["question"],
                    "category": item["category"],
                    "answer": item["answer"],
                    "match_score": 1.0
                }

    best_item = None
    best_score = 0.0
    second_score = 0.0

    for item in KNOWLEDGE_ENTRIES:
        candidate = normalize_text(item["question"])
        candidate_tokens = _tokens(item["question"])

        # Use non-expanded tokens first so generic synonyms do not dominate.
        overlap = len(query_tokens & candidate_tokens)
        union = len(query_tokens | candidate_tokens)
        jaccard = overlap / union if union else 0.0
        coverage = overlap / max(1, len(query_tokens))
        sequence = SequenceMatcher(None, query_norm, candidate).ratio()

        expanded_query = _expanded_tokens(question)
        expanded_candidate = _expanded_tokens(item["question"])
        expanded_overlap = len(expanded_query & expanded_candidate)
        expanded_coverage = expanded_overlap / max(1, len(expanded_query))

        score = (
            0.45 * coverage
            + 0.20 * jaccard
            + 0.15 * sequence
            + 0.20 * expanded_coverage
        )
        score = min(1.0, score)

        if query_norm == candidate:
            score = 1.0

        if score > best_score:
            second_score = best_score
            best_score = score
            best_item = item
        elif score > second_score:
            second_score = score

    if best_item is None or best_score < minimum_score:
        return None

    if second_score and best_score - second_score < 0.035 and best_score < 0.70:
        return None

    return {
        "question": best_item["question"],
        "category": best_item["category"],
        "answer": best_item["answer"],
        "match_score": round(best_score, 3)
    }


def get_question_count():
    return len(KNOWLEDGE_ENTRIES)


def validate_knowledge_base():
    """Return duplicate diagnostics for canonical questions."""
    normalized = [normalize_text(item["question"]) for item in KNOWLEDGE_ENTRIES]
    duplicates = sorted({
        value for value in normalized if normalized.count(value) > 1
    })
    return {
        "count": len(KNOWLEDGE_ENTRIES),
        "category_count": len(get_question_bank()),
        "duplicate_questions": duplicates,
        "valid": len(KNOWLEDGE_ENTRIES) == 200 and not duplicates
    }
