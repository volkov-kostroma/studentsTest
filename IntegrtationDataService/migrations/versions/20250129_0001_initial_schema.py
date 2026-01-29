"""Initial schema - create tables

Revision ID: 0001
Revises: 
Create Date: 2025-01-29

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '0001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Создаём расширение pg_trgm для поиска по фрагменту имени
    op.execute('CREATE EXTENSION IF NOT EXISTS pg_trgm')
    
    # Создаём таблицу периодов
    op.create_table(
        'academic_periods',
        sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column('start_year', sa.Integer(), nullable=False),
        sa.Column('end_year', sa.Integer(), nullable=False),
        sa.Column('year_name', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Индексы для периодов
    op.create_index('ix_academic_periods_year_name', 'academic_periods', ['year_name'], unique=True)
    op.create_index('ix_academic_periods_start_year', 'academic_periods', ['start_year'], unique=False)
    
    # Создаём таблицу групп
    op.create_table(
        'groups',
        sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column('period_id', sa.BigInteger(), nullable=False),
        sa.Column('external_id', sa.BigInteger(), nullable=False),
        sa.Column('name', sa.Text(), nullable=False),
        sa.Column('kurs', sa.Integer(), nullable=True),
        sa.Column('facul', sa.Text(), nullable=True),
        sa.Column('faculty_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.ForeignKeyConstraint(['period_id'], ['academic_periods.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Индексы для групп
    op.create_index('ix_groups_period_external', 'groups', ['period_id', 'external_id'], unique=True)
    op.create_index('ix_groups_period_id', 'groups', ['period_id'], unique=False)
    op.create_index('ix_groups_kurs', 'groups', ['kurs'], unique=False)
    op.create_index('ix_groups_facul', 'groups', ['facul'], unique=False)
    
    # GIN индекс для поиска по фрагменту имени (триграммы)
    op.execute('CREATE INDEX ix_groups_name_trgm ON groups USING GIN (lower(name) gin_trgm_ops)')
    
    # Создаём таблицу журнала синхронизаций
    op.create_table(
        'sync_runs',
        sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column('period_id', sa.BigInteger(), nullable=False),
        sa.Column('started_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.Column('finished_at', sa.DateTime(), nullable=True),
        sa.Column('status', sa.Text(), nullable=False, server_default='running'),
        sa.Column('items_received', sa.Integer(), nullable=True),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(['period_id'], ['academic_periods.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.CheckConstraint("status IN ('running', 'success', 'failed')", name='check_status')
    )
    
    # Индекс для журнала синхронизаций
    op.create_index('ix_sync_runs_period_id', 'sync_runs', ['period_id'], unique=False)


def downgrade():
    # Удаляем таблицы в обратном порядке
    op.drop_table('sync_runs')
    op.drop_table('groups')
    op.drop_table('academic_periods')
    
    # Удаляем расширение
    op.execute('DROP EXTENSION IF EXISTS pg_trgm')
