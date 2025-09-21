import os
import json
import time
import requests
import tempfile
from urllib.parse import urlparse
import google.generativeai as genai
from loguru import logger
from datetime import datetime, timedelta


class GeminiClient:
    def __init__(self, api_key=None, daily_limit=250, rpm_limit=10):
        if api_key:
            self.api_key = api_key
        else:
            self.api_key = os.getenv('GEMINI_API_KEY')
            if not self.api_key:
                raise ValueError("Set GEMINI_API_KEY environment variable or pass api_key")

        self.prompt = '''Return ONLY the category name NO quotation marks, NO square brackets,NO explanations: Beginner Investing,Saving Money,Debt Management,Early Retirement,Personal Budgeting,Smart Shopping,Personal Insurance,Cryptocurrency Investment,Youth Financial Planning,Side Income,Quick DIY Crafts,Creative Recycling,Weird Object Uses,5-Minute Projects,DIY Gift Ideas,Work-Life Balance,Digital Age Grandparents,Bilingual Children,Immigrant Families,Single Parent Families,Digital Parenting,Children & Technology,Long Distance Relationships,Cross-Cultural Marriage,Intergenerational Communication,Biological Weapon,Tactical Nuclear Weapon,Nuclear Bomb,Hydrogen Bomb,Chemical Weapon,Rocket Launcher,Combat Drones,Smart Munitions,Combat Laser,Sniper Rifle,Assault Rifle,Machine Gun,Pistol,Landmines,Cluster Bombs,Stinger Missile,Aircraft Carrier,Submarine,Frigate,Destroyer,Surface-to-Air Missile,Ballistic Missile,Cruise Missile,Drone,Fighter Jet,Bomber,Tank,Armored Personnel Carrier,Self-Propelled Artillery,Mortar,Missile Defense System,Project Management,Gold Investment,Startups,Import & Export,E-commerce,Islamic Finance,Crowdfunding,Financial Consulting,Women Entrepreneurship,Islamic Real Estate Investment,Seductive Roleplay,Action Anime,Tempting Persona,Flirty Expressions,Bold Comments,Wink Tease,Flirty Winks,Suggestive Jokes,Tempting Roles,Daring Scenarios,Alluring Characters,Flirt Dare,Staring Challenge,Animated Movies,Action Movies,Superhero Movies,Martial Arts Movies,Historical Movies,Spy Movies,Crime Movies,War Movies,Sci-Fi Movies,Drama Movies,Horror Movies,Romantic Movies,Biographical Movies,Western Movies,Mystery Movies,Disaster Movies,Comedy Movies,Car Movies,Adventure Movies,Musical Movies,Board Games,Gaming (Console/PC),Mobile Gaming,Josei Anime,Sci-Fi Anime,Drama Anime,Romance Anime,Seinen Anime,Shoujo Anime,Shounen Anime,Comedy Anime,Adventure Anime,Action Manga,Josei Manga,Sci-Fi Manga,Drama Manga,Romance Manga,Seinen Manga,Shoujo Manga,Shounen Manga,Comedy Manga,Adventure Manga,Socialism,Democratic Socialism,Social Democracy,Communism,Capitalism,Neoliberalism,Liberalism,Political Islam,Religious Nationalism,Anarchism,Anarcho-Capitalism,Anarcho-Communism,Trotskyism,Stalinism,Marxism-Leninism,Maoism,Zionism,Nationalism,Arab Nationalism,Liberal Nationalism,New Liberalism,Libertarianism,Fascism,National Socialism,Nazism,Neoconservatism,Conservative Parties,Right-Wing Parties,Liberation Movements,Secular Movements,Populism,Water Conservation,Sustainable Fashion,Sustainable Shopping,Sustainable Living,Waste Recycling,Sustainable Transportation,Home Alternative Energy,Wildlife Conservation,Pranks & Tricks,Carbon Footprint Reduction,Urban Farming,Geographical Discoveries,Navigation History,Economic History,Historic Inventions,Intellectual Movements,Historical Cities,Military History,Religious History,Historical Leaders,World Wars,World Revolutions,Ancient Civilizations,Great Empires,Mathematics History,Medical History,Philosophy History,Art History,Social History,Historical Manuscripts,Ancient Artifacts,Lip Reading Challenge,This or That,Magic Tricks,24 Hour Challenge,TikTok Challenges,Reaction Videos,Celebrity Impersonation,Situation Comedy,Movie Scene Dubbing,POV Challenge,Voice Impressions,Trending Dances,Comedy Shots,Viral Product Testing,Shop With Me,Random Purchase Challenge,Haul Videos,Product Exposé,Job Interview Skills,Personal Branding,Professional Networking,Career Transition,Women Leadership,Freelancing & Independence,Time Management & Productivity,Emotional Intelligence at Work,Public Speaking,Negotiation Skills,Quran Education,Skill Development,Technical Education,Arabic Language Education,Homeschooling,Computer Science,Creative Education,Engineering,Medicine,Law,Memory Challenge,Word Challenges,Traditional Weddings,Family Customs,Traditional Games,Traditional Tools,Traditional Pottery,Traditional Engraving,Folk Proverbs,Folk Medicine,Folk Cuisine,Traditional Architecture,Arabic Calligraphy,Traditional Dances,Traditional Decorations,Folk Music,Folktales,Traditional Dress,Religious Holidays,Funeral Rituals,Marriage Rituals,Birth Rituals,Gaming Tech,Robotics,Biometric Security,Cybersecurity,3D Printing,Photography Gear,Blockchain,Digital Payment Technology,Cloud Computing,Quantum Computing,Motorcycles,Cars & Automotive,Internet of Things (IoT),Biotechnology,Nanotechnology,Integrated Smart Homes,Home Tech & Smart Devices,Big Data,5G Networks,Drones,Smartphones & Reviews,Virtual Reality,Mixed Reality,Augmented Reality,Artificial Intelligence,Machine Learning,Trying New Apps,Global Festivals,Language Learning,Cultural Exchange,Folk Games,Stories & Legends,Global Folk Traditions,Global Wedding Traditions,Traditional Crafts,Traditional Music,Traditional Costumes,Q&A Sessions,Memes,Viral Challenges,Dance Challenges,Transformation Videos,Day in My Life,Podcasts & Conversations,Reaction Videos,Influencer Content,Life Hacks,Content Creation,High Heel Tease,Nighttime Styles,Sensational Dresses,Sensual Corsets,Alluring Lingerie,Stylish Swimwear,Sheer Outfits,Form-Fitting Outfits,Curve Highlight,Mirror Performances,Confident Poses,Shoulder Emphasis,Back Arching,Self-Touching,Playful Smirks,Eye Seduction,Mysterious Gestures,Lip Biting,Intense Gazes,Eyelash Glances,Camera Whispers,Get Ready With Me,Quick Transformations,NATO,Warsaw Pact,Red Army,Royal Saudi Land Forces,Military Intelligence,Military Medical Services,Military Police,Military Logistics,Navy,Army,National Guard,Ground Forces,Air Force,Space Forces,Marines,Coast Guard,Reserve Forces,Air Defense Forces,Royal Navy,US Air Force,Red Cross,United Nations,Cavalry,Special Forces,Artillery,Infantry,Armored Division,Special Operations Forces,Paratroopers,French Foreign Legion,Commando Forces,Sensual Stretch,Slow Motion,Finger Traces,Lip Licking,Belt Play,Chair Dance,Hair Twirling,Teasing Rhythms,Slow Motion Moves,Sensual Dances,Close-Up Angles,Lip Gestures,Gentle Touches,Libyan Revolution,Arab Spring,Syrian Revolution,Spanish Civil War,American Civil War,Rwandan Civil War,Syrian Civil War,Lebanese Civil War,Yemeni Civil War,Bosnian War,Yugoslav Wars,Russo-Japanese War,Mexican-American War,Napoleonic Wars,Crimean War,Hundred Years War,Korean War,Chechen Wars,Falklands War,Vietnam War,International Coalition Against ISIS,Cold War,World War I,World War II,Afghanistan War,Gulf War,Second Gulf War,Iraq War,Peaceful Uprising,Boycott,Popular Resistance,Armed Resistance,Security Wall,Checkpoints,Nakba,Naksa,Zionism,Jewish National Home,General Assembly,Security Council,International Court of Justice,First Intifada,Second Intifada,Palestinian Resistance,Hezbollah,Hamas,Fatah,1948 Arab-Israeli War,Yom Kippur War,War of Attrition,Six-Day War,Suez Crisis,Right to Independence,Right to Security,Right to Run for Office,Right to Vote,Right to Education,Right to Development,Right to Culture,Right to Nationality,Right to Movement,Right to Freedom,Right to Protection from Enforced Disappearance,Right to Protection from Arbitrary Arrest,Right to Protection from Torture,Right to Protection from Domestic Violence,Right to Protection from Sexual Violence,Right to Life,Right to Privacy,Right to Self-Defense,Right to Democracy,Right to Housing,Right to Sovereignty,Right to Health,Right to Transitional Justice,Right to Work,Right to Return to Homeland,Right to Food,Right to Electricity,Right to Fair Trial,Right to Equality,Right to Political Participation,Right to Property,Right to Water,Right to Identity,Right to Clean Environment,Nightlife,Right to Self-Determination,Right to Reparation,Right to Assembly,Right to Free Speech,Right to Association,Right to Non-Discrimination,Right to Know the Truth,Right to Resist Occupation,Palestinian State,Two-State Solution,Autonomy,One-State Solution,Confederation,Partition Plan,Military Incursions,Settlements Expansion,Administrative Detentions,Targeted Assassinations,Blockade,Home Demolitions,Gaza War 2008,Gaza War 2014,Gaza War 2021,Gaza War 2023,Gaza people tragedy,1982 Lebanon War,Local Markets,2006 Lebanon War,Palestinian-Israeli Conflict,Normalization,British Mandate,Religious Discrimination,Racial Discrimination,Nationality-Based Discrimination,Apartheid,Antisemitism,Occupied Golan,West Bank,East Jerusalem,Gaza Strip,Terrorism,Israeli National Security,Humanitarian Crisis,Humanitarian Blockade,Internally Displaced Persons,Palestinian Camps,Humanitarian Aid,Humanitarian Situation,Jewish Refugees,Jewish Immigration,Holocaust,Israeli Occupation,Separation Wall,Jerusalem,Palestinian Refugees,Settlements,Right of Return,Human Rights Violations,Ethnic Cleansing,War Crimes,Crimes Against Humanity,Economic Peace,Arab Peace Initiative,Deal of the Century,Geneva Conventions,International Law,Right to Self-Determination,Recognition of Jewish State,Secure Borders,Unified Jerusalem,Camp David Accords,Oslo Accords,Secret Negotiations,Direct Negotiations,Indirect Negotiations,Peace Process,Arab League,UNRWA,ICRC,Amnesty International,Human Rights Watch,Cultural Neighborhoods,International Criminal Court,European Commission,Irgun,Haganah,Jewish Agency,Stern Gang,Palestinian Authority,PLO,White Paper,Balfour Declaration,Egyptian Mediation,Quartet Committee,American Mediation,European Mediation,Resolution 194,Resolution 242,Resolution 338,Rural Celebrations,Nomadic Life,Livestock Farming,Traditional Farming,Traditional Fishing,Wood-fired Cooking,Folk Medicine,Traditional Architecture,Rural Living,Folk Crafts,City Safety,Hair Styling (Men),Street Art,Local Cafes & Restaurants,Big City Living,Co-living Spaces,Urban Parks,Public Transportation,Aquariums,Pet Toys & Games,Pet Birds,Cat Care,Dog Care,Exotic Pets,Animal Rescue,Pet Training,Home Veterinary Care,Pet Grooming,Pet Videos,Arabic Rap,Social Rap,Narrative Rap,Political Rap,Comedy Rap,Trap,Experimental Rap,New School Rap,Old School Rap,Hip Hop,Anxiety Management,Gratitude Practices,Self-Care Rituals,Trauma Recovery,Mental Health Awareness,Healthy Sleep,Positive Habits,Self-Confidence,Relaxation Exercises,Art Therapy,Modern Spirituality,Life Philosophy,Eastern Philosophy,Positive Psychology,Daily Rituals,Dreams & Interpretation,Energy & Chakras,Conscious Living,Intuition Development,Meditation & Mindfulness,Arabic Rock,Progressive Rock,Alternative Rock,Southern Rock,Industrial Rock,Gothic Rock,Classic Rock,Psychedelic Rock,Metal,Hard Rock,Freestyle Skiing,Extreme Mountain Biking,Surfing,Mountain Climbing,Skydiving,Sandboarding,White Water Rafting,Paragliding,Bungee Jumping,Cave Exploration,Rhythmic Gymnastics,Trampoline,Baseball,Basketball,Football (Soccer),American Football,Bowling,Beach Volleyball,Skiing,Ice Skating,Wrestling,Boxing & MMA,Rowing,Swimming,Diving,Water Skiing,Kayaking,Water Polo,Running & Marathon,Hurdles,Pole Vault,Long Jump,High Jump,Javelin Throw,Hammer Throw,Taekwondo,Judo,Karate,Kung Fu,Fitness Challenge,Gym & Weightlifting,Home Workouts,BMX,Mountain Biking,Tennis,Badminton,Table Tennis,Triathlon,Decathlon,Yoga & Pilates,Dance Workouts,Quick Workouts,Beginner Workouts,Quick Yoga,Hidden City Spots,Safari Tours,Train Travel,Cruise Tours,Cultural Tourism,Air Travel,Luxury Tourism,Religious Tourism,Medical Tourism,Eco-Tourism,Adventure Tourism,Come With Me,Physical Therapy,Therapeutic Nutrition,Alternative Medicine,Stress Management,Meditation,Psychotherapy,Water Challenge,Herbal Medicine,Acupuncture,Massage Therapy,Music Therapy,Weight Loss Tips,ASMR Videos,Seafood,Organic Foods,Grilled Meats,Baking & Desserts,BBQ & Grilling,International Cuisine,Healthy Recipes,Meal Prep,Street Food,Coffee & Tea,Cocktails & Drinks,Trying Difficult Recipes,Food Challenge,Post-Workout Meals,Arabic Sweets,Occasion Cooking,Quick Healthy Recipes,Kids Cooking,Budget Cooking,Restaurant Reviews,Fast Food Reviews,Food Testing,Restaurant Reviews,Traditional Beverages,Local Cuisine,Quick Cooking,Kids DIY Projects,Funny Kids Content,Arabic Astronomy,Biodiversity,Nature Reserves,Arabian Wildlife,Renewable Energy,Prophetic Medicine,Seismology,Oceanography,Meteorology,Desert Plants,Mime Performance,Folk Tales,Poetry,Pottery & Ceramics,Textiles & Embroidery,Handicrafts,Independent Cinema,Theater,Sculpture,Folk Arts,Arabic Calligraphy,Disability Rights,Climate Change Awareness,Womens Rights,Hair Styling (Women),Education for All,Childrens Rights,Poverty Awareness,Pay Equality,Social Justice,Anti-Racism,Mental Health for All,E-Reading,Audiobooks,Religious Translation,Prophetic Hadith,Ancient Manuscripts,Avesta,Tripitaka,Hindu Scriptures,Bible,Torah,Holy Quran,Book Clubs,Quranic Exegesis,Analytical Reading,Speed Reading,Deep Reading,Adult Animation Series,Historical Series,Spy Series,Crime Series,Police Series,Historical Fantasy Series,Sci-Fi Series,Drama Series,Medical Series,Family Series,Lawyer Series,Horror Series,Romantic Series,Biographical Series,Mystery Series,Comedy Series,University Series,School Series,Adventure Series,Reality Series,Arabic Singers,World Music Singers,Classic Singers,Independent Singers,Opera Singers,Blues Singers,Pop Singers,Jazz Singers,Electronic Music Singers,Traditional Music Singers,Smart Storage Solutions,Home Beekeeping,Backyard Poultry,Irrigation Systems,Garden Design,Water Gardens,Organization Hacks,House Tour,Simple Home Decor,Houseplants,Home Farming,Aromatic Plants,Medicinal Plants,Quick Home Fixes,Garden Cooking,Modern Handicrafts,Jewelry Making,Candle Making,Budget Interior Design,Soap & Perfume Making,Digital Art,Modern Calligraphy,Modern Embroidery,Origami Art,Flower Arrangement,Christmas,Eid Al-Adha,Eid Al-Fitr,Ramadan Month,Mothers Day,New Year,Spring Celebrations,Winter Activities,Summer Activities,Autumn Beauty,Learning Musical Instruments,Music Production,Karaoke Challenge,OOTD Content,Clothing Upcycling,Daily Outfits,Closet Tour,Social Documentaries,Economic Documentaries,Environmental Documentaries,Historical Documentaries,Technology Documentaries,Cultural Documentaries,Crime Documentaries,Religious Documentaries,Sports Documentaries,Political Documentaries,Medical Documentaries,Nature Documentaries,Scientific Documentaries,Art Documentaries,Psychological Documentaries,Family Challenges,Gaming Challenges,Photography Challenges,Intelligence Challenges,Drawing Challenges,Dance Challenges,Travel Challenges,Voice Challenges,Cooking Challenges,Comedy Challenges,Fitness Challenges,Makeup Challenges,Fashion Challenges,Youth Fashion,Gen Z Culture,E-Sports,Cosplay Culture,Gaming & Digital Culture,Modern Street Art,Anime & Manga,Global Youth Culture,Global Youth Music,Social Change Movements,Chemical Warfare Victims,Landmine Victims,Poison Gas Victims,Napalm Victims,Cluster Bomb Victims,Genocide,Holocaust,Rwandan Tragedy,Srebrenica Massacre,Psychological War Victims,Nagasaki,Hiroshima,Siege of Leningrad,War Refugees,Child Soldiers,Bombing of Dresden,My Lai Massacre,Song My Massacre,Nanking Massacre,Concentration Camps,Relationship Advice,Fatherhood & Dad Life,Pregnancy & Motherhood,Mens Grooming,Skincare (Men),Skincare (Women),Womens Makeup Tutorials,Nail Art,Womens Health & Wellness,Mens Health & Fitness,Dating (Mens Perspective),Dating (Womens Perspective),Mens Fashion & Style,Womens Fashion & Outfits,Jewelry & Accessories,Saying Yes To Everything,Morning Routine,Night Routine,Day in My Life,Love Stories & Relationships,What is In My Bag,Life Hacks,Mens Lifestyle,Womens Lifestyle'''

        genai.configure(api_key=self.api_key)
        self.client = genai

        self.daily_limit = daily_limit  # 250 RPD
        self.rpm_limit = rpm_limit  # 10 RPM
        self.request_interval = 60.0 / rpm_limit  # 6 seconds between requests

        self.videos_processed_today = 0
        self.total_videos_processed = 0
        self.session_start_time = time.time()
        self.last_request_time = 0
        self.download_dir = tempfile.mkdtemp()

        logger.info(f"Gemini 2.5 Flash Free Tier - Daily: {daily_limit}, RPM: {rpm_limit}")
        logger.info(f"Minimum interval between requests: {self.request_interval:.1f} seconds")

    def wait_for_rate_limit(self):
        """Wait to respect rate limits"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time

        if time_since_last < self.request_interval:
            wait_time = self.request_interval - time_since_last
            logger.info(f"Rate limiting: waiting {wait_time:.1f} seconds...")
            time.sleep(wait_time)

        self.last_request_time = time.time()

    def download_video(self, video_url):
        """Download video from URL to local temporary file"""
        if not video_url or not video_url.strip():
            logger.error("Error: Video URL is empty")
            return None

        try:
            logger.info(f"Downloading media from: {video_url}")
            parsed_url = urlparse(video_url.strip())

            if not parsed_url.scheme or not parsed_url.netloc:
                logger.error("Error: Invalid URL format")
                return None

            filename = os.path.basename(parsed_url.path)
            if not filename or '.' not in filename:
                filename = f"video_{int(time.time())}.mp4"

            audio_extensions = ('.mp3', '.wav', '.m4a', '.aac', '.flac', '.ogg')
            video_extensions = ('.mp4', '.avi', '.mov', '.mkv', '.webm')

            if not filename.lower().endswith(audio_extensions + video_extensions):
                if any(ext in video_url.lower() for ext in ['.mp3', '.wav', '.m4a', '.aac']):
                    filename += '.mp3'
                else:
                    filename += '.mp4'

            local_path = os.path.join(self.download_dir, filename)

            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }

            response = requests.get(video_url.strip(), headers=headers, stream=True, timeout=30)
            response.raise_for_status()

            total_size = int(response.headers.get('content-length', 0))
            downloaded_size = 0

            with open(local_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded_size += len(chunk)
                        if total_size > 0:
                            progress = (downloaded_size / total_size) * 100
                            print(f"\rDownload progress: {progress:.1f}%", end='', flush=True)

            logger.info(f"\nDownloaded: {local_path}")

            if os.path.exists(local_path) and os.path.getsize(local_path) > 0:
                return local_path
            else:
                logger.error("Error: Downloaded file is empty or corrupted")
                return None

        except requests.exceptions.RequestException as e:
            logger.error(f"Network error downloading media: {e}")
            return None
        except Exception as e:
            logger.error(f"Error downloading media: {e}")
            return None

    def upload_and_classify_video(self, video_path):
        """Upload video to Gemini API and get classification"""
        try:
            if not self.check_quota_status():
                return None

            self.wait_for_rate_limit()

            logger.info(f"Uploading video to Gemini API: {video_path}")
            video_file = genai.upload_file(video_path)
            logger.info(f"Upload initiated: {video_file.uri}")

            while video_file.state.name in ["PROCESSING"]:
                logger.info("Waiting for video to be processed...")
                time.sleep(1)
                video_file = genai.get_file(name=video_file.name)

            if video_file.state.name == "FAILED":
                logger.error("Video processing failed")
                return None

            logger.info("Video processing completed!")

            response = genai.GenerativeModel("gemini-2.5-flash").generate_content([video_file, self.prompt])

            classification = response.text.strip()
            logger.info(f"Gemini response: {classification}")

            usage = response.usage_metadata
            logger.info(f"Input tokens: {usage.prompt_token_count}")
            logger.info(f"Output tokens: {usage.candidates_token_count}")
            logger.info(f"Total tokens: {usage.total_token_count}")

            try:
                genai.delete_file(name=video_file.name)
                logger.info("Deleted uploaded file from Gemini")
            except Exception as e:
                logger.error(f"Warning: Could not delete file: {e}")

            return classification

        except Exception as e:
            logger.error(f"Error with Gemini API: {e}")
            if self.is_quota_exhausted_error(str(e)):
                self.save_quota_exhaustion()
                logger.error("STOPPING DUE TO DAILY QUOTA - Will resume in 24 hours")
                return "QUOTA_EXHAUSTED"

            if "429" in str(e) or "quota" in str(e).lower() or "rate limit" in str(e).lower():
                logger.warning("Rate limit exceeded! Consider waiting before continuing.")
            return None

    def is_quota_exhausted_error(self, error_str):
        """Check if error is daily quota exhaustion"""
        return ("429" in error_str and
                "quota" in error_str.lower() and
                "GenerateRequestsPerDayPerProjectPerModel-FreeTier" in error_str)

    def save_quota_exhaustion(self):
        """Save quota exhaustion timestamp"""
        quota_data = {
            "exhausted_at": datetime.now().isoformat(),
            "retry_after": (datetime.now() + timedelta(hours=24)).isoformat()
        }
        with open("gemini_quota_state.json", "w") as f:
            json.dump(quota_data, f)
        logger.error("DAILY QUOTA EXHAUSTED - Saved state for 24h wait")

    def check_quota_status(self):
        """Check if we can make requests"""

        if not os.path.exists("gemini_quota_state.json"):
            return True

        with open("gemini_quota_state.json", "r") as f:
            quota_data = json.load(f)

        retry_time = datetime.fromisoformat(quota_data["retry_after"])
        if datetime.now() < retry_time:
            hours_left = (retry_time - datetime.now()).total_seconds() / 3600
            logger.warning(f"Still in quota wait. {hours_left:.1f} hours remaining")
            return False
        else:
            os.remove("gemini_quota_state.json")
            logger.info("Quota renewed - resuming")
            return True

    def cleanup_file(self, file_path):
        """Clean up a single downloaded file"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Deleted file: {os.path.basename(file_path)}")
                return True
        except Exception as e:
            logger.error(f"Could not delete file {file_path}: {e}")
        return False

    def cleanup_temp_directory(self):
        """Clean up the entire temporary directory"""
        import shutil
        try:
            if os.path.exists(self.download_dir):
                shutil.rmtree(self.download_dir)
                logger.info("Cleaned temp directory")
        except Exception as e:
            logger.error(f"Error cleaning temp directory: {e}")

    def classify_video_from_url(self, video_url):
        """Complete workflow: download, classify, and cleanup"""
        print(f"Processing video URL: {video_url}")

        # Download video
        video_path = self.download_video(video_url)
        if not video_path:
            logger.info("Download failed.")
            return None

        result = self.upload_and_classify_video(video_path)

        self.cleanup_file(video_path)

        return result

    def close(self):
        """Clean up resources"""
        self.cleanup_temp_directory()

