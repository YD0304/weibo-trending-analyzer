from datetime import datetime, timezone
from sqlalchemy import BigInteger, Boolean, Float, ForeignKey, Index, Integer, SmallInteger, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Snapshot(Base):
    __tablename__ = "snapshots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    collected_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(timezone.utc)
    )
    entries: Mapped[list["TrendingEntry"]] = relationship("TrendingEntry", back_populates="snapshot")


class TrendingEntry(Base):
    __tablename__ = "trending_entries"
    __table_args__ = (
        Index("ix_trending_entries_topic_created", "topic_name", "created_at"),
        Index("ix_trending_entries_snapshot_id", "snapshot_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    snapshot_id: Mapped[int] = mapped_column(Integer, ForeignKey("snapshots.id"), nullable=False)
    rank: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    topic_name: Mapped[str] = mapped_column(Text, nullable=False)
    heat_score: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    category: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_breaking: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_anomaly: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    anomaly_type: Mapped[str | None] = mapped_column(Text, nullable=True)
    z_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    rank_delta: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(timezone.utc)
    )

    snapshot: Mapped["Snapshot"] = relationship("Snapshot", back_populates="entries")
