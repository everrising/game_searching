from typing import List, Dict, Any, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime
import json
import os
import logging
import uuid

logger = logging.getLogger(__name__)

@dataclass
class GameHistoryEntry:
    game_title: str
    genres: List[str] = field(default_factory=list)
    playtime_hours: float = 0.0
    rating: int = 5
    last_played: Optional[str] = None
    platform: str = "PC"
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "game_title": self.game_title,
            "genres": self.genres,
            "playtime_hours": self.playtime_hours,
            "rating": self.rating,
            "last_played": self.last_played,
            "platform": self.platform
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "GameHistoryEntry":
        return cls(
            game_title=data.get("game_title", ""),
            genres=data.get("genres", []),
            playtime_hours=data.get("playtime_hours", 0.0),
            rating=data.get("rating", 5),
            last_played=data.get("last_played"),
            platform=data.get("platform", "PC")
        )

@dataclass
class PlayerProfile:
    profile_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    player_name: str = ""
    weekly_playtime_hours: float = 10.0
    preferred_platforms: List[str] = field(default_factory=lambda: ["PC"])
    game_history: List[GameHistoryEntry] = field(default_factory=list)
    favorite_genres: List[str] = field(default_factory=list)
    disliked_genres: List[str] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "profile_id": self.profile_id,
            "player_name": self.player_name,
            "weekly_playtime_hours": self.weekly_playtime_hours,
            "preferred_platforms": self.preferred_platforms,
            "game_history": [g.to_dict() for g in self.game_history],
            "favorite_genres": self.favorite_genres,
            "disliked_genres": self.disliked_genres,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PlayerProfile":
        profile = cls(
            profile_id=data.get("profile_id", str(uuid.uuid4())[:8]),
            player_name=data.get("player_name", ""),
            weekly_playtime_hours=data.get("weekly_playtime_hours", 10.0),
            preferred_platforms=data.get("preferred_platforms", ["PC"]),
            favorite_genres=data.get("favorite_genres", []),
            disliked_genres=data.get("disliked_genres", []),
            created_at=data.get("created_at", datetime.now().isoformat()),
            updated_at=data.get("updated_at", datetime.now().isoformat())
        )
        profile.game_history = [
            GameHistoryEntry.from_dict(g) for g in data.get("game_history", [])
        ]
        return profile
    
    def add_game_history(self, game: GameHistoryEntry) -> None:
        for i, existing in enumerate(self.game_history):
            if existing.game_title == game.game_title:
                self.game_history[i] = game
                self.updated_at = datetime.now().isoformat()
                return
        self.game_history.append(game)
        self.updated_at = datetime.now().isoformat()
    
    def get_top_genres(self, limit: int = 5) -> List[str]:
        genre_scores: Dict[str, float] = {}
        
        for entry in self.game_history:
            for genre in entry.genres:
                score = entry.rating * max(1, entry.playtime_hours / 10)
                if genre in genre_scores:
                    genre_scores[genre] += score
                else:
                    genre_scores[genre] = score
        
        for genre in self.favorite_genres:
            if genre in genre_scores:
                genre_scores[genre] *= 1.5
            else:
                genre_scores[genre] = 10.0
        
        sorted_genres = sorted(genre_scores.items(), key=lambda x: x[1], reverse=True)
        return [genre for genre, score in sorted_genres[:limit]]
    
    def get_playtime_category(self) -> str:
        hours = self.weekly_playtime_hours
        if hours < 5:
            return "casual"
        elif hours < 15:
            return "moderate"
        elif hours < 30:
            return "dedicated"
        else:
            return "hardcore"

class PlayerProfileManager:
    def __init__(self, storage_dir: str = "data"):
        self.storage_dir = storage_dir
        self._ensure_storage_dir()
    
    def _ensure_storage_dir(self) -> None:
        if not os.path.exists(self.storage_dir):
            os.makedirs(self.storage_dir)
    
    def _get_profile_path(self, profile_id: str) -> str:
        return os.path.join(self.storage_dir, f"profile_{profile_id}.json")
    
    def save_profile(self, profile: PlayerProfile) -> bool:
        try:
            profile.updated_at = datetime.now().isoformat()
            path = self._get_profile_path(profile.profile_id)
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(profile.to_dict(), f, ensure_ascii=False, indent=2)
            logger.info(f"Saved profile: {profile.profile_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to save profile: {e}")
            return False
    
    def load_profile(self, profile_id: str) -> Optional[PlayerProfile]:
        try:
            path = self._get_profile_path(profile_id)
            if not os.path.exists(path):
                return None
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return PlayerProfile.from_dict(data)
        except Exception as e:
            logger.error(f"Failed to load profile {profile_id}: {e}")
            return None
    
    def create_profile(self, player_name: str = "") -> PlayerProfile:
        profile = PlayerProfile(player_name=player_name)
        self.save_profile(profile)
        logger.info(f"Created new profile: {profile.profile_id}")
        return profile
    
    def delete_profile(self, profile_id: str) -> bool:
        try:
            path = self._get_profile_path(profile_id)
            if os.path.exists(path):
                os.remove(path)
                logger.info(f"Deleted profile: {profile_id}")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to delete profile {profile_id}: {e}")
            return False
    
    def list_profiles(self) -> List[Dict[str, Any]]:
        profiles = []
        try:
            for filename in os.listdir(self.storage_dir):
                if filename.startswith("profile_") and filename.endswith(".json"):
                    profile_id = filename.replace("profile_", "").replace(".json", "")
                    profile = self.load_profile(profile_id)
                    if profile:
                        profiles.append({
                            "profile_id": profile.profile_id,
                            "player_name": profile.player_name,
                            "game_count": len(profile.game_history),
                            "weekly_playtime": profile.weekly_playtime_hours,
                            "updated_at": profile.updated_at
                        })
        except Exception as e:
            logger.error(f"Failed to list profiles: {e}")
        return profiles

profile_manager = PlayerProfileManager()
