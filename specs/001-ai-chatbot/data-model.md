# Data Model: AI-Powered Todo Chatbot

## Entity: Task

**Description**: Represents a user's todo item
**Fields**:
- id (UUID/Integer): Primary key
- user_id (String/UUID): Foreign key to user (for isolation)
- title (String): Task title/description
- description (Text): Optional detailed description
- completed (Boolean): Completion status
- created_at (DateTime): Timestamp of creation
- updated_at (DateTime): Timestamp of last update

**Validation Rules**:
- Title must not be empty
- user_id must reference valid user
- created_at and updated_at automatically managed

**State Transitions**:
- Created with completed=False
- Updated to completed=True when marked complete
- Updated to completed=False if uncompleted

## Entity: Conversation

**Description**: Represents a user's conversation thread
**Fields**:
- id (UUID/Integer): Primary key
- user_id (String/UUID): Foreign key to user (for isolation)
- created_at (DateTime): Timestamp of creation
- updated_at (DateTime): Timestamp of last activity

**Validation Rules**:
- user_id must reference valid user
- created_at and updated_at automatically managed

## Entity: Message

**Description**: Represents individual messages within a conversation
**Fields**:
- id (UUID/Integer): Primary key
- user_id (String/UUID): Foreign key to user (for isolation)
- conversation_id (UUID/Integer): Foreign key to conversation
- role (String): Message role (user/system/assistant)
- content (Text): Message content
- timestamp (DateTime): When message was created

**Validation Rules**:
- user_id must reference valid user
- conversation_id must reference valid conversation
- role must be one of: user, system, assistant
- content must not be empty
- timestamp automatically managed

## Relationships

- User (1) : Task (Many) - one user to many tasks
- User (1) : Conversation (Many) - one user to many conversations
- Conversation (1) : Message (Many) - one conversation to many messages
- User (1) : Message (Many) - one user to many messages

## Indexes

- Task: user_id, created_at (for user-specific queries and ordering)
- Conversation: user_id, updated_at (for user-specific queries and recency)
- Message: conversation_id, timestamp (for conversation chronology)
- Message: user_id (for user-specific access control)