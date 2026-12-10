"""crop-to-product processing options and reference economics

Revision ID: 0005
Revises: 0004
Create Date: 2026-12-10

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0005"
down_revision: Union[str, Sequence[str], None] = "0004"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


_ESTIMATE_BASIS = (
    "Illustrative planning estimate only; validate local processing costs and selling prices before investment."
)

_OPTIONS = [
    ("Wheat", "Wheat flour", "Milling", "Clean, condition, mill and sieve grain into flour; bran is a secondary output.", 90.0, 550.0, 250000.0, 4200.0, "Staple flour demand; bran can be sold separately."),
    ("Wheat", "Wheat semolina", "Milling and grading", "Mill suitable wheat and grade the coarse endosperm fraction as semolina.", 78.0, 700.0, 300000.0, 5000.0, "Demand from bakeries and packaged-food producers."),
    ("Tomato", "Tomato puree", "Pulping and pasteurization", "Wash, sort, pulp, concentrate and hygienically pack ripe tomatoes.", 72.0, 1500.0, 500000.0, 6500.0, "Food-service and institutional demand; cold-chain access matters."),
    ("Tomato", "Dried tomato", "Solar or mechanical drying", "Slice and dry sorted tomatoes to reduce moisture and extend shelf life.", 12.0, 3000.0, 180000.0, 32000.0, "Small-volume ingredient market; verify buyer and quality requirements."),
    ("Mustard", "Mustard oil", "Expeller pressing and filtration", "Clean and press mustard seed, then settle and filter the extracted oil.", 32.0, 1800.0, 450000.0, 14500.0, "Edible-oil retail and local wholesale channels."),
    ("Mustard", "Mustard oil cake", "Oil pressing by-product", "Collect and grade the press cake produced during mustard oil extraction.", 62.0, 500.0, 0.0, 3600.0, "Potential livestock-feed or soil-amendment market; check local standards."),
    ("Turmeric", "Turmeric powder", "Boiling, drying and grinding", "Cure rhizomes, dry thoroughly, polish if required, and grind to powder.", 85.0, 1000.0, 220000.0, 16000.0, "Spice retail and food-processing demand; quality and curcumin content affect price."),
    ("Potato", "Potato chips", "Slicing, frying and packaging", "Wash, peel as needed, slice, fry or dehydrate, season and pack.", 30.0, 3200.0, 600000.0, 22000.0, "Branded snack opportunity depends on packaging and distribution."),
    ("Mango", "Mango pulp", "Pulping and thermal processing", "Wash, peel, pulp, strain and heat-process ripe fruit for storage or bulk sale.", 60.0, 2200.0, 550000.0, 14500.0, "Seasonal demand from beverage, dessert and food manufacturers."),
    ("Chilli", "Chilli powder", "Drying and grinding", "Dry ripe chillies to safe moisture, remove stems, grind and pack.", 82.0, 1200.0, 250000.0, 21000.0, "Spice trade and food-processing demand; colour and pungency matter."),
    ("Onion", "Dehydrated onion flakes", "Dehydration and grading", "Peel, slice, dehydrate and grade onions into shelf-stable flakes.", 10.0, 3500.0, 700000.0, 38000.0, "Ingredient and export-oriented buyers; confirm grade and moisture specs."),
]


def upgrade() -> None:
    op.create_table(
        "crop_product_options",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("crop_name", sa.String(length=100), nullable=False),
        sa.Column("product_name", sa.String(length=120), nullable=False),
        sa.Column("processing_method", sa.String(length=120), nullable=False),
        sa.Column("method_description", sa.Text(), nullable=False),
        sa.Column("output_yield_pct", sa.Float(), nullable=False),
        sa.Column("processing_cost_per_quintal_inr", sa.Float(), nullable=False),
        sa.Column("equipment_cost_inr", sa.Float(), nullable=False),
        sa.Column("indicative_price_per_quintal_inr", sa.Float(), nullable=False),
        sa.Column("market_opportunity", sa.Text(), nullable=False),
        sa.Column("estimate_basis", sa.String(length=240), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("(CURRENT_TIMESTAMP)"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("(CURRENT_TIMESTAMP)"), nullable=False),
        sa.CheckConstraint("output_yield_pct > 0 AND output_yield_pct <= 100", name="valid_output_yield_pct"),
        sa.CheckConstraint("processing_cost_per_quintal_inr >= 0", name="nonnegative_processing_cost"),
        sa.CheckConstraint("equipment_cost_inr >= 0", name="nonnegative_equipment_cost"),
        sa.CheckConstraint("indicative_price_per_quintal_inr > 0", name="positive_indicative_price"),
        sa.PrimaryKeyConstraint("id", name="pk_crop_product_options"),
        sa.UniqueConstraint("crop_name", "product_name", name="uq_crop_product_options_crop_product"),
    )
    op.create_index("ix_crop_product_options_crop_name", "crop_product_options", ["crop_name"], unique=False)
    op.bulk_insert(
        sa.table(
            "crop_product_options",
            sa.column("crop_name", sa.String()),
            sa.column("product_name", sa.String()),
            sa.column("processing_method", sa.String()),
            sa.column("method_description", sa.Text()),
            sa.column("output_yield_pct", sa.Float()),
            sa.column("processing_cost_per_quintal_inr", sa.Float()),
            sa.column("equipment_cost_inr", sa.Float()),
            sa.column("indicative_price_per_quintal_inr", sa.Float()),
            sa.column("market_opportunity", sa.Text()),
            sa.column("estimate_basis", sa.String()),
        ),
        [
            dict(zip(
                ("crop_name", "product_name", "processing_method", "method_description", "output_yield_pct", "processing_cost_per_quintal_inr", "equipment_cost_inr", "indicative_price_per_quintal_inr", "market_opportunity", "estimate_basis"),
                (*option, _ESTIMATE_BASIS),
            ))
            for option in _OPTIONS
        ],
    )


def downgrade() -> None:
    op.drop_index("ix_crop_product_options_crop_name", table_name="crop_product_options")
    op.drop_table("crop_product_options")
