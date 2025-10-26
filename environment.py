import os

class Environment:
    @staticmethod
    def setup():
        """Setup environment variables and paths"""
        # Create necessary directories
        directories = [
            'uploads/id_proofs',
            'uploads/event_banners', 
            'uploads/user_photos',
            'data/models',
            'database/migrations'
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
            print(f"✅ Created directory: {directory}")
        
        print("🎉 Environment setup completed!")

if __name__ == '__main__':
    Environment.setup()