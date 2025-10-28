// MongoDB initialization script for MIT-HPI-XBUILDER

// Switch to the application database
db = db.getSiblingDB('mithpi_xbuilder');

// Create collections
db.createCollection('website_collection');
db.createCollection('website_gpt_collection');
db.createCollection('pitch_deck_collection');
db.createCollection('web_data_collection');
db.createCollection('human_evaluation_collection');

// Create indexes for better performance
db.website_collection.createIndex({ "url": 1 }, { unique: true });
db.website_collection.createIndex({ "created_at": 1 });
db.website_collection.createIndex({ "company_name": 1 });

db.website_gpt_collection.createIndex({ "url": 1 });
db.website_gpt_collection.createIndex({ "created_at": 1 });

db.pitch_deck_collection.createIndex({ "filename": 1 });
db.pitch_deck_collection.createIndex({ "created_at": 1 });
db.pitch_deck_collection.createIndex({ "company_name": 1 });

db.web_data_collection.createIndex({ "url": 1 });
db.web_data_collection.createIndex({ "created_at": 1 });

db.human_evaluation_collection.createIndex({ "evaluation_id": 1 }, { unique: true });
db.human_evaluation_collection.createIndex({ "created_at": 1 });

// Create application user
db.createUser({
  user: 'xbuilder',
  pwd: 'xbuilder123',
  roles: [
    {
      role: 'readWrite',
      db: 'mithpi_xbuilder'
    }
  ]
});

print('MongoDB initialization completed successfully!');








